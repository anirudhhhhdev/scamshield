"""Account basics (A10) and privacy of saved messages (B11)."""
import uuid

import pymongo
from bson import ObjectId

from app.config import get_settings
from app.services.privacy import mask_secrets

PW = "secret123"


def _new(client):
    email = f"a{uuid.uuid4().hex[:8]}@example.com"
    r = client.post("/api/auth/register", json={"name": "A", "email": email, "password": PW})
    return email, {"Authorization": f"Bearer {r.json()['token']}"}, r.json()["user"]["id"]


def _db():
    s = get_settings()
    return pymongo.MongoClient(s.mongo_uri)[s.mongo_db]


def test_change_password_logs_out_other_sessions(client):
    email, h1, _ = _new(client)
    h2 = {"Authorization": "Bearer " + client.post("/api/auth/login", json={"email": email, "password": PW}).json()["token"]}
    bad = client.post("/api/auth/change-password", json={"current_password": "nope", "new_password": "newsecret1"}, headers=h1)
    assert bad.status_code == 400
    r = client.post("/api/auth/change-password", json={"current_password": PW, "new_password": "newsecret1"}, headers=h1)
    assert r.status_code == 200
    fresh = {"Authorization": f"Bearer {r.json()['token']}"}
    assert client.get("/api/auth/me", headers=fresh).status_code == 200
    assert client.get("/api/auth/me", headers=h1).status_code == 401
    assert client.get("/api/auth/me", headers=h2).status_code == 401
    assert client.post("/api/auth/login", json={"email": email, "password": "newsecret1"}).status_code == 200


def test_logout_everywhere(client):
    email, h1, _ = _new(client)
    h2 = {"Authorization": "Bearer " + client.post("/api/auth/login", json={"email": email, "password": PW}).json()["token"]}
    assert client.post("/api/auth/logout-all", headers=h1).status_code == 204
    assert client.get("/api/auth/me", headers=h1).status_code == 401
    assert client.get("/api/auth/me", headers=h2).status_code == 401
    assert client.post("/api/auth/login", json={"email": email, "password": PW}).status_code == 200


def test_delete_account_removes_everything(client):
    email, h, uid = _new(client)
    client.post("/api/checks", json={"text": "Your OTP is 482913. Do not share it with anyone."}, headers=h)
    client.post("/api/reports", json={"kind": "upi", "value": "del.test@ybl"}, headers=h)
    assert client.request("DELETE", "/api/auth/me", json={"password": PW, "confirm": "yes"}, headers=h).status_code == 422
    assert client.request("DELETE", "/api/auth/me", json={"password": "x", "confirm": "DELETE"}, headers=h).status_code == 400
    assert client.request("DELETE", "/api/auth/me", json={"password": PW, "confirm": "DELETE"}, headers=h).status_code == 204
    db, oid = _db(), ObjectId(uid)
    assert db.users.count_documents({"_id": oid}) == 0
    assert db.checks.count_documents({"user_id": oid}) == 0 and db.reports.count_documents({"user_id": oid}) == 0
    assert client.get("/api/auth/me", headers=h).status_code == 401
    assert client.post("/api/auth/login", json={"email": email, "password": PW}).status_code == 401


def test_export_my_data(client):
    _, h, uid = _new(client)
    client.post("/api/checks", json={"text": "hello, lunch at 1?"}, headers=h)
    client.post("/api/reports", json={"kind": "upi", "value": "exp.test@ybl", "note": "odd"}, headers=h)
    data = client.get("/api/auth/me/export", headers=h).json()
    assert data["account"]["id"] == uid and "password_hash" not in data["account"]
    assert len(data["checks"]) == 1 and len(data["reports"]) == 1 and data["reports"][0]["note"] == "odd"


def test_demo_account_cannot_change_password_or_delete(client):
    _, h, uid = _new(client)
    _db().users.update_one({"_id": ObjectId(uid)}, {"$set": {"is_demo": True}})
    assert client.post("/api/auth/change-password", json={"current_password": PW, "new_password": "hijacked1"},
                       headers=h).status_code == 403
    assert client.post("/api/auth/logout-all", headers=h).status_code == 403
    assert client.request("DELETE", "/api/auth/me", json={"password": PW, "confirm": "DELETE"}, headers=h).status_code == 403


def test_saved_checks_mask_secrets_but_analysis_uses_the_full_text(client):
    _, h, _ = _new(client)
    text = "482913 is your OTP for txn of Rs 2,000 on HDFC card XX1234. UPI Ref 412345678901. Call 9876543210"
    r = client.post("/api/checks", json={"text": text}, headers=h).json()
    assert "482913" not in r["text"] and "1234." not in r["text"] and "412345678901" not in r["text"]
    assert "9876543210" in r["text"] and "Rs 2,000" in r["text"]
    stored = client.get(f"/api/checks/{r['id']}", headers=h).json()
    assert all("482913" not in s["text"] for s in stored["result"]["spans"])
    assert len(r["text"]) == len(text)  # same length, so saved highlight offsets still line up


def test_mask_secrets_examples():
    assert mask_secrets("Share OTP 3381 with your delivery partner") == "Share OTP •••• with your delivery partner"
    assert mask_secrets("Your Uber ride PIN is 4821.") == "Your Uber ride PIN is ••••."
    assert mask_secrets("Tumhari video mere paas hai. 5000 bhejo") == "Tumhari video mere paas hai. 5000 bhejo"
    assert mask_secrets("a/c 12345678901 blocked") == "a/c ••••••••••• blocked"


def test_delete_all_history(client):
    _, h, _ = _new(client)
    for i in range(3):
        client.post("/api/checks", json={"text": f"message number {i} hello there"}, headers=h)
    assert client.delete("/api/checks", headers=h).status_code == 204
    assert client.get("/api/checks", headers=h).json()["total"] == 0


def test_retention_ttl_index_exists(client):
    idx = _db().checks.index_information()["retention_ttl"]
    assert idx["expireAfterSeconds"] == get_settings().check_retention_days * 86400
