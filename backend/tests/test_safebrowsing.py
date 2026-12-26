"""Optional Google Safe Browsing link check (B8). Google is replaced; no request leaves the test."""
import pytest

from app.config import get_settings
from app.services import safebrowsing as sb
from app.services.outbound import OutboundError

BAD = "https://example.org/pay"


@pytest.fixture
def google(monkeypatch):
    monkeypatch.setattr(get_settings(), "safe_browsing_api_key", "test-key")
    sb.clear_cache()
    calls = []

    def fake(url, payload, headers, timeout):
        urls = [e["url"] for e in payload["threatInfo"]["threatEntries"]]
        calls.append(urls)
        return {"matches": [{"threatType": "SOCIAL_ENGINEERING", "threat": {"url": u}} for u in urls if u == BAD]}
    monkeypatch.setattr(sb, "post_json", fake)
    yield calls
    sb.clear_cache()


@pytest.mark.parametrize("raw,out", [
    ("example.org/a?otp=123#x", "http://example.org/a"),
    ("https://user:pw@example.org:8443/a", "https://example.org:8443/a"),
    ("http://192.168.1.1/admin", None),
    ("http://localhost/x", None),
    ("http://example.org:bad/", None),
])
def test_only_the_public_address_is_sent(raw, out):
    assert sb.clean(raw) == out


def test_listed_link_makes_the_message_a_scam(client, google):
    msg = {"text": f"Hi, the lunch menu is at {BAD}?name=asha see you at one"}
    r = client.post("/api/check/analyze", json=msg).json()
    assert r["verdict"] == "Scam" and r["status"] == "decided" and r["score"] >= r["thresholds"]["scam"]
    flag = next(f for f in r["flags"] if f["id"] == "safe_browsing")
    assert flag["hit"] and "suspected phishing" in flag["label"]
    assert google == [[BAD]]
    client.post("/api/check/analyze", json=msg)
    assert len(google) == 1  # answered from the cache


def test_lookup_reports_the_result(client, google):
    bad = client.post("/api/lookup", json={"value": BAD}).json()
    assert bad["risk"] == "high" and bad["safe_browsing"] == "listed"
    good = client.post("/api/lookup", json={"value": "https://www.onlinesbi.sbi"}).json()
    assert good["risk"] == "low" and good["safe_browsing"] == "not_listed"


def test_google_outage_does_not_break_checks(client, google, monkeypatch):
    before = client.post("/api/check/analyze", json={"text": "see https://example.com/menu for lunch today"}).json()
    sb.clear_cache()

    def fail(*a, **k):
        raise OutboundError("TimeoutError")
    monkeypatch.setattr(sb, "post_json", fail)
    after = client.post("/api/check/analyze", json={"text": "see https://example.com/menu for lunch today"})
    assert after.status_code == 200 and after.json() == before
    assert client.post("/api/lookup", json={"value": BAD}).json()["safe_browsing"] == "not_checked"


def test_without_a_key_nothing_is_sent(client, google, monkeypatch):
    monkeypatch.setattr(get_settings(), "safe_browsing_api_key", "")
    r = client.post("/api/lookup", json={"value": BAD}).json()
    assert "safe_browsing" not in r and google == []
