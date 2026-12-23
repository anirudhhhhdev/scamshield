"""Demo data relative to today and automatic re-seed (A1), demo banner flag and one-click demo (A2, A4)."""
import time
from datetime import datetime, timedelta, timezone

import pymongo

from app.config import get_settings
from app.services import demo


def _db():
    s = get_settings()
    return pymongo.MongoClient(s.mongo_uri, tz_aware=True)[s.mongo_db]


def _wait_seeded_after(t: datetime, timeout=20):
    end = time.time() + timeout
    while time.time() < end:
        u = _db().users.find_one({"email": demo.DEMO_EMAIL})
        if u and u.get("demo_seeded_at") and u["demo_seeded_at"] > t:
            return u
        time.sleep(0.2)
    raise AssertionError("demo was not re-seeded")


def test_one_click_demo_seeds_recent_data(client):
    r = client.post("/api/auth/demo")
    assert r.status_code == 200 and r.json()["user"]["is_demo"] is True
    h = {"Authorization": f"Bearer {r.json()['token']}"}
    ins = client.get("/api/insights?days=30", headers=h).json()
    assert ins["totals"]["checks"] > 20
    today = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d")
    newest = client.get("/api/checks?limit=1", headers=h).json()["items"][0]["created_at"]
    assert datetime.fromisoformat(newest) > datetime.now(timezone.utc) - timedelta(hours=12)
    assert sum(d["Safe"] + d["Suspicious"] + d["Scam"] for d in ins["per_day"][-2:]) > 0, today
    # the demo sees its own community data
    assert client.post("/api/lookup", json={"value": "sbi.refund24@ybl"}, headers=h).json()["reports"]["count"] >= 3


def test_stale_demo_is_reseeded_on_login(client):
    client.post("/api/auth/demo")  # make sure it exists
    three_days_ago = datetime.now(timezone.utc) - timedelta(days=3)
    db = _db()
    u = db.users.find_one({"email": demo.DEMO_EMAIL})
    db.users.update_one({"_id": u["_id"]}, {"$set": {"demo_seeded_at": three_days_ago}})
    # simulate old data: move every demo check back by 3 days
    old_ids = [c["_id"] for c in db.checks.find({"user_id": u["_id"]}, {"_id": 1})]
    r = client.post("/api/auth/login", json={"email": demo.DEMO_EMAIL, "password": demo.DEMO_PASSWORD})
    assert r.status_code == 200 and r.json()["demo_refreshing"] is True
    _wait_seeded_after(three_days_ago + timedelta(days=2))
    new_ids = {c["_id"] for c in db.checks.find({"user_id": u["_id"]}, {"_id": 1})}
    assert new_ids and not (new_ids & set(old_ids))


def test_fresh_demo_is_not_reseeded(client):
    client.post("/api/auth/demo")
    r = client.post("/api/auth/login", json={"email": demo.DEMO_EMAIL, "password": demo.DEMO_PASSWORD})
    assert r.json()["demo_refreshing"] is False


def test_is_stale_threshold(monkeypatch):
    now = datetime.now(timezone.utc)
    monkeypatch.setattr(get_settings(), "demo_reseed_hours", 12)
    assert demo.is_stale({"demo_seeded_at": None}, now)
    assert demo.is_stale({"demo_seeded_at": now - timedelta(hours=13)}, now)
    assert not demo.is_stale({"demo_seeded_at": now - timedelta(hours=1)}, now)


def test_demo_timestamps_include_today_and_stay_in_window():
    import random
    now = datetime.now(timezone.utc)
    ts = demo.timestamps(random.Random(1), 80, now)
    assert sum(now - t < timedelta(hours=9) for t in ts) >= 6
    assert all(timedelta(0) <= now - t <= timedelta(days=demo.DAYS + 1) for t in ts)
