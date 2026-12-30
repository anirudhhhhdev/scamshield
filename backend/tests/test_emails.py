import pytest

from app.services.analyzer import analyze
from app.services.emails import analyze_email
from app.services.identifiers import extract


def kinds(text):
    return [(i["kind"], i["value"]) for i in extract(text)]


def test_an_email_address_is_not_read_as_a_upi_id():
    # before v2.3.0 this was found as the UPI ID "billing@paypa1"
    assert ("email", "billing@paypa1-support.com") in kinds("Write to billing@paypa1-support.com today")
    assert all(k != "upi" for k, _ in kinds("Write to billing@paypa1-support.com today"))


def test_a_upi_id_is_still_a_upi_id():
    assert ("upi", "ravi@okaxis") in kinds("Send 500 to ravi@okaxis please")


@pytest.mark.parametrize("address,brand,risk", [
    ("sbi.support@gmail.com", None, "medium"),   # claims to be staff, free address
    ("anyone@gmail.com", "Amazon", "high"),       # the message names a company, free address
    ("christina.rao@gmail.com", None, "low"),     # a person ("hr" inside a name is not the word "hr")
])
def test_email_risk(address, brand, risk):
    assert analyze_email(address, brand)["risk"] == risk


def test_a_scam_email_is_flagged_with_the_reason():
    r = analyze("Your Amazon account is suspended. Reply to amazon.support@gmail.com with your password within 24 hours.", None, {})
    assert r["verdict"] != "Safe"
    assert next(f for f in r["flags"] if f["id"] == "risky_email")["hit"]


def test_lookup_accepts_an_email_but_offers_no_report(client):
    r = client.post("/api/lookup", json={"value": "sbi.support@gmail.com"})
    assert r.status_code == 200, r.text
    assert r.json()["kind"] == "email" and r.json()["risk"] == "medium" and r.json()["report_target"] is None


def test_security_headers_on_every_answer(client):
    for r in (client.get("/api/health"), client.post("/api/check/analyze", json={"text": ""}), client.get("/api/nope")):
        assert r.headers["x-content-type-options"] == "nosniff"
        assert r.headers["x-frame-options"] == "DENY"
        assert r.headers["cache-control"] == "no-store"
