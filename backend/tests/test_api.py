import uuid

import pytest

SCAM = "Dear SBI customer, your account will be blocked today. Update KYC immediately: http://sbi-kyc.xyz/login"
SAFE = "482913 is your OTP for txn of Rs 2,000 at Amazon on HDFC card XX1234. Do not share it with anyone."


def _new_user(client):
    r = client.post("/api/auth/register", json={"name": "U", "email": f"u{uuid.uuid4().hex[:8]}@example.com",
                                                "password": "secret123"})
    return {"Authorization": f"Bearer {r.json()['token']}"}


@pytest.fixture()
def user(client):
    return _new_user(client)


def test_requires_auth(client):
    # B1: analysing and lookups work without an account; history, reports and insights do not
    assert client.post("/api/check/analyze", json={"text": "hi there, how are you"}).status_code == 200
    assert client.post("/api/checks", json={"text": "hi"}).status_code == 401
    assert client.get("/api/checks").status_code == 401
    assert client.post("/api/reports", json={"kind": "phone", "value": "9811122233"}).status_code == 401
    assert client.get("/api/insights").status_code == 401


def test_analyze_live_does_not_save(client, user):
    r = client.post("/api/check/analyze", json={"text": SCAM}, headers=user)
    assert r.status_code == 200
    body = r.json()
    assert body["verdict"] == "Scam" and body["category"] == "kyc_bank"
    assert body["spans"] and body["advice"]
    assert client.get("/api/checks", headers=user).json()["total"] == 0


def test_validation_errors(client, user):
    r = client.post("/api/check/analyze", json={"text": "   "}, headers=user)
    assert r.status_code == 422 and r.json()["status"] == 422
    assert client.post("/api/check/analyze", json={"text": "x" * 2001}, headers=user).status_code == 422
    big = client.post("/api/check/analyze", content=b"{" + b" " * 70000 + b"}", headers=user | {"Content-Type": "application/json"})
    assert big.status_code == 413


def test_save_history_filters_and_pagination(client, user):
    ids = []
    for text in [SCAM, SAFE, SAFE + " ", SCAM + "!"]:
        r = client.post("/api/checks", json={"text": text, "sender": "9876543210"}, headers=user)
        assert r.status_code == 201
        ids.append(r.json()["id"])
    page = client.get("/api/checks?limit=3", headers=user).json()
    assert page["total"] == 4 and len(page["items"]) == 3 and page["next_cursor"]
    assert page["items"][0]["id"] == ids[-1]  # newest first
    rest = client.get(f"/api/checks?limit=3&cursor={page['next_cursor']}", headers=user).json()
    assert len(rest["items"]) == 1 and rest["next_cursor"] is None
    scams = client.get("/api/checks?verdict=Scam", headers=user).json()
    assert scams["total"] == 2 and all(i["verdict"] == "Scam" for i in scams["items"])
    assert client.get("/api/checks?q=OTP", headers=user).json()["total"] == 2
    assert client.get("/api/checks?category=nope", headers=user).status_code == 422

    detail = client.get(f"/api/checks/{ids[0]}", headers=user).json()
    assert detail["result"]["verdict"] == "Scam"
    other = _new_user(client)
    assert client.get(f"/api/checks/{ids[0]}", headers=other).status_code == 404
    assert client.delete(f"/api/checks/{ids[0]}", headers=other).status_code == 404
    assert client.delete(f"/api/checks/{ids[0]}", headers=user).status_code == 204
    assert client.get("/api/checks", headers=user).json()["total"] == 3


def _aged_user(client, hours=48):
    """A user whose account is old enough for their reports to count (B10)."""
    from datetime import datetime, timedelta, timezone
    h = _new_user(client)
    uid = client.get("/api/auth/me", headers=h).json()["id"]
    import pymongo
    from bson import ObjectId

    from app.config import get_settings
    s = get_settings()
    pymongo.MongoClient(s.mongo_uri)[s.mongo_db].users.update_one(
        {"_id": ObjectId(uid)}, {"$set": {"created_at": datetime.now(timezone.utc) - timedelta(hours=hours)}})
    return h


def test_reports_unique_and_counted(client):
    phone = "9811122233"
    users = [_aged_user(client) for _ in range(3)]
    r = client.post("/api/reports", json={"kind": "phone", "value": "+91 98111 22233", "category": "kyc_bank"}, headers=users[0])
    assert r.status_code == 201 and r.json()["value"] == phone and r.json()["counts"] is True
    dup = client.post("/api/reports", json={"kind": "phone", "value": phone, "category": "otp_harvest"}, headers=users[0])
    assert dup.status_code == 409
    assert client.post("/api/reports", json={"kind": "phone", "value": "09811122233"}, headers=users[1]).status_code == 201
    assert client.post("/api/reports", json={"kind": "phone", "value": "12345"}, headers=users[1]).status_code == 422

    look = client.post("/api/lookup", json={"value": "98111 22233"}, headers=users[0]).json()
    assert look["kind"] == "phone" and look["reports"]["count"] == 2
    assert look["risk"] == "low" and look["flags"][0]["severity"] == "info"  # 2 unverified reports: info only
    assert "unverified" in look["flags"][0]["label"] and look["display_value"] == "98xxxxxx33"

    msg = f"Hello, call me on {phone} regarding your parcel"
    before = client.post("/api/check/analyze", json={"text": msg}, headers=users[0]).json()
    assert not next(f for f in before["flags"] if f["id"] == "community_report")["hit"]
    assert client.post("/api/reports", json={"kind": "phone", "value": phone}, headers=users[2]).status_code == 201
    res = client.post("/api/check/analyze", json={"text": msg}, headers=users[0]).json()
    flag = next(f for f in res["flags"] if f["id"] == "community_report")
    assert flag["hit"] and res["components"]["community"] > 0
    assert any(s["source"] == "report" for s in res["spans"])
    look = client.post("/api/lookup", json={"value": phone}).json()
    assert look["reports"]["count"] == 3 and look["risk"] == "medium"

    mine = client.get("/api/reports", headers=users[0]).json()["items"]
    assert mine[0]["total_reports"] == 3
    # phone numbers are not listed publicly (privacy); URLs and UPI IDs are
    top = client.get("/api/reports/top", headers=users[0]).json()["items"]
    assert all(t["kind"] in ("url", "upi") for t in top)
    assert client.delete(f"/api/reports/{mine[0]['id']}", headers=users[1]).status_code == 404
    assert client.delete(f"/api/reports/{mine[0]['id']}", headers=users[0]).status_code == 204


def test_lookup_kinds(client, user):
    upi = client.post("/api/lookup", json={"value": "sbi-refund@ybl"}, headers=user).json()
    assert upi["kind"] == "upi" and upi["risk"] == "high"
    url = client.post("/api/lookup", json={"value": "https://onlinesbi.sbi"}, headers=user).json()
    assert url["kind"] == "url" and url["risk"] == "low" and url["official_brand"] == "SBI"
    link = client.post("/api/lookup", json={"value": "upi://pay?pa=kyc.help@ybl&am=10&tn=KYC"}, headers=user).json()
    assert link["kind"] == "upi_link" and link["report_target"] == {"kind": "upi", "value": "kyc.help@ybl"}
    assert client.post("/api/lookup", json={"value": "12"}, headers=user).status_code == 422


def test_insights(client, user):
    client.post("/api/checks", json={"text": SCAM}, headers=user)
    client.post("/api/checks", json={"text": SAFE}, headers=user)
    ins = client.get("/api/insights", headers=user).json()
    assert len(ins["per_day"]) == 30
    assert sum(d["Safe"] + d["Suspicious"] + d["Scam"] for d in ins["per_day"]) == 2
    assert ins["totals"]["checks"] == 2 and ins["totals"]["flagged_share"] == 0.5
    assert {c["category"] for c in ins["categories"]} == {"kyc_bank", "legit_transactional"}
    assert "top_reported" in ins


def test_model_info(client):
    m = client.get("/api/model").json()
    assert m["available"] and 0 < m["card"]["metrics"]["main_model_test"]["synthetic_test"]["f1"] <= 1
    # legacy summary fields were removed (B15)
    assert not {"heldout_binary", "heldout_category", "naive_random_split", "dataset"} & set(m)


@pytest.mark.parametrize("value", [
    "hello", "hello there friend", "your account will be blocked", "http://hello", "12345 67", "hello.",
    "click http://hdfcbamk.com/login now", "foo://bar", "namaste@ok axis",
])
def test_lookup_says_so_when_the_text_is_not_a_link(client, value):
    """Ordinary words used to get "No issues found", which reads like an all-clear."""
    r = client.post("/api/lookup", json={"value": value})
    assert r.status_code == 422 and "does not look like a link" in r.json()["detail"]


@pytest.mark.parametrize("value, risk", [
    ("onlinesbi.sbi", "low"), ("https://www.onlinesbi.sbi/login", "low"), ("bit.ly/3kycupd", "medium"),
    ("http://hdfcbamk.com/login", "high"), ("http://192.168.10.5/kyc", "high"), ("192.168.10.5/kyc", "high"),
    ("xn--sb-lka.com", "high"), ("http://3232238085/kyc", "medium"),
])
def test_lookup_still_checks_every_kind_of_link(client, value, risk):
    r = client.post("/api/lookup", json={"value": value})
    assert r.status_code == 200 and r.json()["kind"] == "url" and r.json()["risk"] == risk
