"""Guest checks (B1), endpoint limits (A8), demo isolation (A2) and community-report abuse rules (B10)."""
import uuid
from datetime import datetime, timedelta, timezone

import pymongo
import pytest
from bson import ObjectId

from app import ratelimit
from app.config import get_settings

UPI = "friend.innocent@oksbi"


def _db():
    s = get_settings()
    return pymongo.MongoClient(s.mongo_uri)[s.mongo_db]


def _user(client, age_hours=0, demo=False):
    r = client.post("/api/auth/register", json={"name": "C", "email": f"c{uuid.uuid4().hex[:8]}@example.com",
                                                "password": "secret123"})
    h = {"Authorization": f"Bearer {r.json()['token']}"}
    uid = ObjectId(r.json()["user"]["id"])
    upd = {"created_at": datetime.now(timezone.utc) - timedelta(hours=age_hours)}
    if demo:
        upd["is_demo"] = True
    _db().users.update_one({"_id": uid}, {"$set": upd})
    return h


def _report(client, h, value=UPI, kind="upi"):
    return client.post("/api/reports", json={"kind": kind, "value": value, "category": "upi_collect"}, headers=h)


def test_throwaway_accounts_cannot_flag_someone(client):
    """The reproduced attack: 3 brand-new accounts report a friend's UPI ID."""
    value = f"victim{uuid.uuid4().hex[:5]}@oksbi"
    for _ in range(3):
        r = _report(client, _user(client), value)
        assert r.status_code == 201 and r.json()["counts"] is False
    look = client.post("/api/lookup", json={"value": value}).json()
    assert look["reports"]["count"] == 0 and look["risk"] == "low"
    msg = f"Hi, please send the rent to {value} today"
    res = client.post("/api/check/analyze", json={"text": msg}).json()
    assert not next(f for f in res["flags"] if f["id"] == "community_report")["hit"]


def test_demo_reports_never_reach_real_users(client):
    value = f"demo{uuid.uuid4().hex[:5]}@ybl"
    demos = [_user(client, age_hours=100, demo=True) for _ in range(3)]
    for h in demos:
        assert _report(client, h, value).status_code == 201
    assert client.post("/api/lookup", json={"value": value}).json()["reports"]["count"] == 0
    real = _user(client, age_hours=100)
    assert all(t["value"] != value for t in client.get("/api/reports/top", headers=real).json()["items"])
    # the demo account itself still sees them, so the demo keeps working
    assert client.post("/api/lookup", json={"value": value}, headers=demos[0]).json()["reports"]["count"] == 3


def test_report_limit_per_user_per_day(client, monkeypatch):
    monkeypatch.setattr(ratelimit.REPORT_PER_USER_DAY, "limit", 2)
    h = _user(client, age_hours=48)
    codes = [_report(client, h, f"x{i}{uuid.uuid4().hex[:4]}@ybl").status_code for i in range(3)]
    assert codes == [201, 201, 429]


def test_admin_can_hide_an_identifier(client, monkeypatch):
    value = f"hide{uuid.uuid4().hex[:5]}@ybl"
    for _ in range(3):
        _report(client, _user(client, age_hours=48), value)
    assert client.post("/api/lookup", json={"value": value}).json()["reports"]["count"] == 3
    other = _user(client)
    assert client.post("/api/admin/moderation", json={"kind": "upi", "value": value}, headers=other).status_code == 403
    admin = _user(client)
    email = client.get("/api/auth/me", headers=admin).json()["email"]
    monkeypatch.setattr(get_settings(), "admin_emails", email)
    r = client.post("/api/admin/moderation", json={"kind": "upi", "value": value, "reason": "harassment"}, headers=admin)
    assert r.status_code == 200 and r.json()["hidden"] is True
    assert client.post("/api/lookup", json={"value": value}).json()["reports"]["count"] == 0


def test_top_list_shows_no_phone_numbers_or_notes(client):
    for _ in range(3):
        h = _user(client, age_hours=48)
        client.post("/api/reports", json={"kind": "phone", "value": "9811100099", "note": "my neighbour"}, headers=h)
    items = client.get("/api/reports/top", headers=_user(client)).json()["items"]
    assert all(i["kind"] != "phone" and "note" not in i for i in items)


def test_guest_check_is_rate_limited_and_not_saved(client, monkeypatch):
    monkeypatch.setattr(ratelimit.GUEST_PER_MIN, "limit", 2)
    codes = [client.post("/api/check/analyze", json={"text": "hello, are we still meeting today?"}).status_code
             for _ in range(3)]
    assert codes == [200, 200, 429]
    r = client.post("/api/check/analyze", json={"text": "hello, are we still meeting today?"})
    assert int(r.headers["Retry-After"]) >= 1 and "sign in" in r.json()["detail"].lower()
    # a signed-in user has separate, higher limits
    assert client.post("/api/check/analyze", json={"text": "hello, are we still meeting?"},
                       headers=_user(client)).status_code == 200


@pytest.mark.parametrize("path,body", [
    ("/api/checks", {"text": "hello, are we still meeting today?"}),
    ("/api/lookup", {"value": "bit.ly/abc"}),
])
def test_endpoint_limits_return_429(client, monkeypatch, path, body):
    for lim in (ratelimit.SAVE_PER_USER, ratelimit.LOOKUP_PER_USER):
        monkeypatch.setattr(lim, "limit", 2)
    h = _user(client)
    codes = [client.post(path, json=body, headers=h).status_code for _ in range(3)]
    assert codes[2] == 429


def test_demo_account_write_cap(client, monkeypatch):
    monkeypatch.setattr(ratelimit.DEMO_WRITES, "limit", 2)
    h = _user(client, demo=True)
    codes = [client.post("/api/checks", json={"text": f"test message number {i} for the demo"}, headers=h).status_code
             for i in range(3)]
    assert codes == [201, 201, 429]


def test_old_reports_are_backfilled(client):
    import asyncio

    from app.db import backfill_report_eligibility, close_client
    db = _db()
    now = datetime.now(timezone.utc)
    old = db.users.insert_one({"email": f"o{uuid.uuid4().hex[:6]}@x.com", "created_at": now - timedelta(days=10)}).inserted_id
    new = db.users.insert_one({"email": f"n{uuid.uuid4().hex[:6]}@x.com", "created_at": now}).inserted_id
    a = db.reports.insert_one({"user_id": old, "kind": "upi", "value": "a@ybl", "created_at": now}).inserted_id
    b = db.reports.insert_one({"user_id": new, "kind": "upi", "value": "b@ybl", "created_at": now}).inserted_id

    from app import db as dbmod
    saved, dbmod._client = dbmod._client, None  # the app's client belongs to the TestClient's loop

    async def run():
        try:
            return await backfill_report_eligibility()
        finally:
            await close_client()
    try:
        assert asyncio.run(run()) >= 2
    finally:
        dbmod._client = saved
    assert db.reports.find_one({"_id": a})["eligible"] is True
    assert db.reports.find_one({"_id": b})["eligible"] is False
