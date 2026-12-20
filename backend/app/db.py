import asyncio
import logging

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo import ASCENDING, DESCENDING
from pymongo.errors import OperationFailure

from .config import get_settings

_client: AsyncIOMotorClient | None = None
log = logging.getLogger("scamshield.db")
# set by ensure_indexes_forever(); read by /api/health
state = {"indexes_ready": False, "last_error": None}


def get_client() -> AsyncIOMotorClient:
    global _client
    if _client is None:
        _client = AsyncIOMotorClient(get_settings().mongo_uri, serverSelectionTimeoutMS=4000, tz_aware=True)
    return _client


def get_db() -> AsyncIOMotorDatabase:
    return get_client()[get_settings().mongo_db]


async def close_client() -> None:
    global _client
    if _client is not None:
        _client.close()
        _client = None


async def ensure_indexes() -> None:
    db = get_db()
    await db.users.create_index("email", unique=True)
    # history: newest first per user, optionally filtered by verdict / category
    await db.checks.create_index([("user_id", ASCENDING), ("_id", DESCENDING)])
    await db.checks.create_index([("user_id", ASCENDING), ("verdict", ASCENDING), ("_id", DESCENDING)])
    await db.checks.create_index([("user_id", ASCENDING), ("category", ASCENDING), ("_id", DESCENDING)])
    await db.checks.create_index([("user_id", ASCENDING), ("created_at", DESCENDING)])
    # one report per user per identifier; lookups by identifier
    await db.reports.create_index([("user_id", ASCENDING), ("kind", ASCENDING), ("value", ASCENDING)],
                                  unique=True, name="uniq_user_identifier")
    await db.reports.create_index([("kind", ASCENDING), ("value", ASCENDING)])
    await db.reports.create_index([("user_id", ASCENDING), ("_id", DESCENDING)])
    await db.moderation.create_index([("kind", ASCENDING), ("value", ASCENDING)], unique=True)
    await ensure_retention_ttl()


async def ensure_retention_ttl() -> None:
    """B11: saved checks expire `check_retention_days` after they were made (MongoDB TTL index,
    removed by the server about once a minute). Changing the setting updates the index in place."""
    seconds = int(get_settings().check_retention_days * 86400)
    db = get_db()
    try:
        await db.checks.create_index("created_at", name="retention_ttl", expireAfterSeconds=seconds)
    except OperationFailure:  # same index, different expiry: change it in place
        await db.command({"collMod": "checks", "index": {"name": "retention_ttl", "expireAfterSeconds": seconds}})


async def backfill_report_eligibility() -> int:
    """One-off migration (B10): reports saved before the `eligible` flag existed get it, using the
    same rule as new reports (account >= 24 h old at report time, not a demo account)."""
    from datetime import timedelta
    db = get_db()
    n = 0
    async for r in db.reports.find({"eligible": {"$exists": False}}, {"user_id": 1, "created_at": 1, "demo": 1}):
        u = await db.users.find_one({"_id": r["user_id"]}, {"created_at": 1, "is_demo": 1}) or {}
        demo = bool(r.get("demo") or u.get("is_demo"))
        made = u.get("created_at")
        ok = not demo and made is not None and r["created_at"] - made >= timedelta(hours=24)
        await db.reports.update_one({"_id": r["_id"]}, {"$set": {"eligible": ok, "demo": demo}})
        n += 1
    return n


async def ensure_indexes_forever(first_delay: float = 0.0, max_delay: float = 60.0) -> None:
    """Create indexes in the background, retrying with backoff while MongoDB is unreachable.
    The API starts anyway and reports `degraded` until this succeeds (A11)."""
    delay = first_delay or 2.0
    while True:
        try:
            await ensure_indexes()
            migrated = await backfill_report_eligibility()
            if migrated:
                log.info("backfilled eligibility on %d old reports", migrated)
            state.update(indexes_ready=True, last_error=None)
            log.info("indexes ready")
            return
        except Exception as e:  # noqa: BLE001 - any driver / DNS / auth error: keep retrying
            state.update(indexes_ready=False, last_error=f"{type(e).__name__}: {e}"[:300])
            log.warning("MongoDB not ready (%s), retrying in %.0fs", type(e).__name__, delay)
            await asyncio.sleep(delay)
            delay = min(delay * 2, max_delay)
