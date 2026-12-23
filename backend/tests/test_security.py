"""Security fixes from the Dec-2026 review: client IP (A5), lock-out (A6), bounded limiter memory (A7),
sign-up / endpoint limits (A8) and the bcrypt 72-byte rule (A9)."""
import uuid

import pytest

from app import ratelimit
from app.auth import limiter
from app.config import get_settings


def _register(client, password="secret123"):
    email = f"s{uuid.uuid4().hex[:8]}@example.com"
    r = client.post("/api/auth/register", json={"name": "S", "email": email, "password": password})
    assert r.status_code == 201, r.text
    return email


def _login(client, email, password, xff=None):
    headers = {"X-Forwarded-For": xff} if xff else {}
    return client.post("/api/auth/login", json={"email": email, "password": password}, headers=headers)


@pytest.fixture()
def behind_one_proxy(monkeypatch):
    monkeypatch.setattr(get_settings(), "trusted_proxy_hops", 1)


def test_spoofed_forwarded_for_cannot_reset_the_counter(client, behind_one_proxy, monkeypatch):
    """The proxy appends the real IP on the right; the attacker controls only the left part."""
    monkeypatch.setattr(get_settings(), "login_email_free_failures", 100)  # isolate the (email, IP) limit
    email = _register(client)
    real = "203.0.113.9"
    codes = [_login(client, email, "wrongpass", f"10.0.0.{i}, {real}").status_code for i in range(10)]
    assert codes == [401] * 10
    spoofed = _login(client, email, "wrongpass", f"10.0.0.99, {real}")
    assert spoofed.status_code == 429
    assert int(spoofed.headers["Retry-After"]) >= 1


def test_forwarded_header_ignored_without_trusted_proxy(client, monkeypatch):
    monkeypatch.setattr(get_settings(), "trusted_proxy_hops", 0)  # local development
    monkeypatch.setattr(get_settings(), "login_email_free_failures", 100)
    email = _register(client)
    for i in range(10):
        _login(client, email, "wrongpass", f"10.0.0.{i}")
    assert _login(client, email, "wrongpass", "10.0.0.200").status_code == 429


def test_client_ip_picks_rightmost_trusted_entry(monkeypatch):
    from starlette.requests import Request

    def req(xff):
        headers = [(b"x-forwarded-for", xff.encode())] if xff is not None else []
        return Request({"type": "http", "headers": headers, "client": ("198.51.100.1", 1234)})

    monkeypatch.setattr(get_settings(), "trusted_proxy_hops", 1)
    assert ratelimit.client_ip(req("1.1.1.1, 2.2.2.2")) == "2.2.2.2"
    assert ratelimit.client_ip(req(None)) == "198.51.100.1"
    monkeypatch.setattr(get_settings(), "trusted_proxy_hops", 2)
    assert ratelimit.client_ip(req("1.1.1.1, 2.2.2.2, 3.3.3.3")) == "2.2.2.2"
    assert ratelimit.client_ip(req("3.3.3.3")) == "198.51.100.1"  # shorter than the chain
    monkeypatch.setattr(get_settings(), "trusted_proxy_hops", 0)
    assert ratelimit.client_ip(req("1.1.1.1")) == "198.51.100.1"


def test_attacker_cannot_lock_out_the_owner(client, behind_one_proxy, monkeypatch):
    """A6: failures from the attacker's IP block that (email, IP) pair; the owner on another IP only
    sees the short per-email delay, never the 5-minute block."""
    email = _register(client)
    for _ in range(10):
        _login(client, email, "wrongpass", "198.51.100.66")
    assert _login(client, email, "wrongpass", "198.51.100.66").status_code == 429
    # the owner, from another IP, after the per-email delay has passed
    n, _ = limiter.email[email]
    limiter.email[email] = (n, 0.0)  # pretend the delay elapsed
    assert _login(client, email, "secret123", "203.0.113.50").status_code == 200


def test_per_email_delay_grows_and_is_capped(client, behind_one_proxy):
    s = get_settings()
    assert limiter.delay(s.login_email_free_failures - 1) == 0
    assert limiter.delay(s.login_email_free_failures) == 1
    assert limiter.delay(s.login_email_free_failures + 3) == 8
    assert limiter.delay(100) == s.login_email_max_delay_s
    email = _register(client)
    for i in range(s.login_email_free_failures + 1):  # each from a different IP
        _login(client, email, "wrongpass", f"198.51.100.{i}")
    r = _login(client, email, "secret123", "203.0.113.1")
    assert r.status_code == 429 and "wait" in r.json()["detail"]


def test_limiter_memory_is_bounded(monkeypatch):
    """A7: checks never create entries; failures expire and the cache has a size cap."""
    lim = ratelimit.Limit("t", 3, 60)
    for i in range(1000):
        assert lim.retry_after(f"k{i}") is None
    assert len(lim) == 0
    small = ratelimit.Limit("t2", 3, 60)
    small._hits = ratelimit.TTLCache(maxsize=50, ttl=60)
    for i in range(500):
        small.hit(f"k{i}")
    assert len(small) == 50
    before = len(limiter)
    limiter.check("nobody@example.com", "1.2.3.4")
    assert len(limiter) == before


def test_successful_login_creates_no_limiter_entry(client):
    email = _register(client)
    before = len(limiter)
    assert _login(client, email, "secret123").status_code == 200
    assert len(limiter) == before


def test_register_limited_per_ip(client, behind_one_proxy, monkeypatch):
    monkeypatch.setattr(ratelimit.REGISTER_PER_IP, "limit", 5)
    codes = []
    for _ in range(6):
        r = client.post("/api/auth/register", json={"name": "B", "email": f"b{uuid.uuid4().hex[:8]}@example.com",
                                                    "password": "secret123"}, headers={"X-Forwarded-For": "192.0.2.7"})
        codes.append(r.status_code)
    assert codes[:5] == [201] * 5 and codes[5] == 429
    assert "Retry-After" in r.headers
    other = client.post("/api/auth/register", json={"name": "B", "email": f"b{uuid.uuid4().hex[:8]}@example.com",
                                                    "password": "secret123"}, headers={"X-Forwarded-For": "192.0.2.8"})
    assert other.status_code == 201


def test_emoji_password_over_72_bytes_rejected_with_friendly_message(client):
    pw = "🔒" * 20  # 20 characters, 80 bytes in UTF-8
    assert len(pw) < 72 and len(pw.encode()) > 72
    r = client.post("/api/auth/register", json={"name": "E", "email": f"e{uuid.uuid4().hex[:8]}@example.com",
                                                "password": pw})
    assert r.status_code == 422
    assert "too long" in r.json()["detail"][0]["msg"].lower()
    ok = "🔒" * 18  # exactly 72 bytes
    r = client.post("/api/auth/register", json={"name": "E", "email": f"e{uuid.uuid4().hex[:8]}@example.com",
                                                "password": ok})
    assert r.status_code == 201
