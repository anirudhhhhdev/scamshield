"""Password reset by e-mail (A10). The provider is replaced; nothing is sent."""
import uuid

import pytest

from app import auth
from app.config import get_settings
from app.security import create_reset_token, create_token
from app.services import mailer
from app.services.outbound import OutboundError

PW, NEW = "secret123", "newsecret1"


@pytest.fixture
def outbox(monkeypatch):
    s = get_settings()
    monkeypatch.setattr(s, "brevo_api_key", "test-key")
    monkeypatch.setattr(s, "email_from", "noreply@example.com")
    monkeypatch.setattr(s, "site_url", "https://site.example/")
    sent = []
    monkeypatch.setattr(mailer, "post_json", lambda url, payload, headers, timeout: sent.append(payload) or {})
    return sent


def _new(client):
    email = f"r{uuid.uuid4().hex[:8]}@example.com"
    r = client.post("/api/auth/register", json={"name": "R", "email": email, "password": PW}).json()
    return email, r["user"]["id"], {"Authorization": f"Bearer {r['token']}"}


def _token(mail):
    return mail["textContent"].split("#token=")[1].split()[0]


def _reset(client, token, pw=NEW):
    return client.post("/api/auth/reset-password", json={"token": token, "new_password": pw})


def test_off_without_keys(client):
    assert client.get("/api/auth/features").json() == {"password_reset": False, "safe_browsing": False}
    assert client.post("/api/auth/forgot-password", json={"email": "a@example.com"}).status_code == 503


def test_full_reset_works_once_and_ends_sessions(client, outbox):
    email, _, h = _new(client)
    assert client.get("/api/auth/features").json()["password_reset"] is True
    assert client.post("/api/auth/forgot-password", json={"email": email.upper()}).status_code == 202
    assert [m["to"] for m in outbox] == [[{"email": email}]]
    assert "https://site.example/reset-password#token=" in outbox[0]["textContent"]
    token = _token(outbox[0])
    assert _reset(client, token).status_code == 204
    assert client.get("/api/auth/me", headers=h).status_code == 401
    assert client.post("/api/auth/login", json={"email": email, "password": PW}).status_code == 401
    assert client.post("/api/auth/login", json={"email": email, "password": NEW}).status_code == 200
    assert _reset(client, token, "another-one1").status_code == 400


def test_same_answer_for_unknown_and_demo_accounts(client, outbox):
    email, _, _ = _new(client)
    client.post("/api/auth/demo")
    answers = [client.post("/api/auth/forgot-password", json={"email": e})
               for e in (email, "nobody@example.com", "demo@scamshield.app")]
    assert len({(a.status_code, a.text) for a in answers}) == 1
    assert len(outbox) == 1


def test_at_most_three_emails_an_hour(client, outbox):
    email, _, _ = _new(client)
    assert {client.post("/api/auth/forgot-password", json={"email": email}).status_code for _ in range(5)} == {202}
    assert len(outbox) == 3


def test_tokens_cannot_be_swapped_or_expired(client, outbox, monkeypatch):
    _, uid, _ = _new(client)
    assert _reset(client, create_token(uid, 0)).status_code == 400  # a sign-in token is not a reset link
    reset = create_reset_token(uid, 0)
    assert client.get("/api/auth/me", headers={"Authorization": f"Bearer {reset}"}).status_code == 401
    monkeypatch.setattr(get_settings(), "reset_expire_minutes", -1)
    assert _reset(client, create_reset_token(uid, 0)).status_code == 400
    assert _reset(client, "junk").status_code == 400


def test_provider_failure_keeps_the_answer_and_logs_no_address(client, outbox, monkeypatch):
    email, _, _ = _new(client)

    def fail(*a, **k):
        raise OutboundError("HTTP 401")
    monkeypatch.setattr(mailer, "post_json", fail)
    logged = []
    monkeypatch.setattr(auth.log, "error", lambda msg, *args: logged.append(msg % args))
    assert client.post("/api/auth/forgot-password", json={"email": email}).status_code == 202
    assert len(logged) == 1 and "HTTP 401" in logged[0] and email not in logged[0]
