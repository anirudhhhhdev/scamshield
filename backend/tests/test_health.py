"""A11 (health / start-up / 503) and B15 (streaming body limit, version from the model card)."""
import asyncio
import uuid

import pytest
from pymongo.errors import ServerSelectionTimeoutError

from app import db as dbmod
from app import main
from app.config import get_settings


def _user(client):
    r = client.post("/api/auth/register", json={"name": "H", "email": f"h{uuid.uuid4().hex[:8]}@example.com",
                                                "password": "secret123"})
    return {"Authorization": f"Bearer {r.json()['token']}"}


@pytest.fixture()
def mongo_down(monkeypatch):
    class DownDB:
        def __getattr__(self, name):
            return self

        def __getitem__(self, name):
            return self

        async def command(self, *a, **k):
            raise ServerSelectionTimeoutError("no servers")

        async def find_one(self, *a, **k):
            raise ServerSelectionTimeoutError("no servers")

    down = DownDB()
    for mod in ("app.main", "app.security", "app.db"):
        monkeypatch.setattr(f"{mod}.get_db", lambda: down)
    yield


def test_health_is_degraded_not_500_when_mongo_is_down(client, mongo_down):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "degraded"


def test_public_health_hides_details_in_production(client, monkeypatch):
    monkeypatch.setattr(main.settings, "env", "production")
    body = client.get("/api/health").json()
    assert body == {"status": "ok"}


def test_admin_sees_health_details_in_production(client, monkeypatch):
    h = _user(client)
    email = client.get("/api/auth/me", headers=h).json()["email"]
    monkeypatch.setattr(main.settings, "env", "production")
    monkeypatch.setattr(main.settings, "admin_emails", email)
    body = client.get("/api/health", headers=h).json()
    assert body["status"] == "ok" and body["db"] == "connected" and "model_error" in body


def test_db_outage_gives_503_not_401(client, mongo_down):
    """A database error during auth must not look like a bad session (the UI would log the user out)."""
    import jwt
    from bson import ObjectId
    tok = jwt.encode({"sub": str(ObjectId()), "tv": 0, "exp": 9999999999}, get_settings().jwt_secret, algorithm="HS256")
    r = client.get("/api/auth/me", headers={"Authorization": f"Bearer {tok}"})
    assert r.status_code == 503
    assert client.get("/api/auth/me", headers={"Authorization": "Bearer not-a-token"}).status_code == 401


def test_checks_and_lookups_work_without_the_database(client, monkeypatch):
    """Found with the container test: a message with a link got 503 because of the community reports."""
    from app.services import community

    async def down(*a, **k):
        raise ServerSelectionTimeoutError("no servers")

    async def slow(*a, **k):
        await asyncio.sleep(5)

    monkeypatch.setattr(community, "LOOKUP_TIMEOUT_S", 0.05)
    for broken in (down, slow):
        monkeypatch.setattr(community, "report_counts", broken)
        monkeypatch.setattr(community, "report_summary", broken)
        r = client.post("/api/check/analyze", json={"text": "Your SBI account is blocked, update KYC at http://sbi-kyc.xyz"})
        assert r.status_code == 200 and r.json()["verdict"] == "Scam"
        r = client.post("/api/lookup", json={"value": "http://sbi-kyc.xyz"})
        assert r.status_code == 200 and r.json()["risk"] == "high" and r.json()["reports"]["unavailable"] is True


def test_startup_survives_unreachable_mongo(monkeypatch):
    calls = {"n": 0}

    async def flaky():
        calls["n"] += 1
        if calls["n"] < 3:
            raise ServerSelectionTimeoutError("dns")

    async def nothing_to_backfill():
        return 0

    monkeypatch.setattr(dbmod, "ensure_indexes", flaky)
    monkeypatch.setattr(dbmod, "backfill_report_eligibility", nothing_to_backfill)
    monkeypatch.setitem(dbmod.state, "indexes_ready", False)
    asyncio.run(dbmod.ensure_indexes_forever(first_delay=0.01, max_delay=0.02))
    assert calls["n"] == 3 and dbmod.state["indexes_ready"] and dbmod.state["last_error"] is None


def test_chunked_body_over_limit_is_rejected(client):
    h = _user(client)

    def gen():
        for _ in range(100):
            yield b" " * 1000  # 100 kB without a Content-Length header

    r = client.post("/api/check/analyze", content=gen(), headers=h | {"Content-Type": "application/json"})
    assert r.status_code == 413
    ok = client.post("/api/check/analyze", json={"text": "hello, how are you doing today?"}, headers=h)
    assert ok.status_code == 200


def test_api_version_comes_from_model_card(client):
    assert client.get("/openapi.json").json()["info"]["version"] == client.get("/api/model").json()["model_version"]
