import asyncio
import logging

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo import ASCENDING, DESCENDING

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


async def ensure_indexes_forever(first_delay: float = 0.0, max_delay: float = 60.0) -> None:
    """Create indexes in the background, retrying with backoff while MongoDB is unreachable.
    The API starts anyway and reports `degraded` until this succeeds (A11)."""
    delay = first_delay or 2.0
    while True:
        try:
            await ensure_indexes()
            state.update(indexes_ready=True, last_error=None)
            log.info("indexes ready")
            return
        except Exception as e:  # noqa: BLE001 - any driver / DNS / auth error: keep retrying
            state.update(indexes_ready=False, last_error=f"{type(e).__name__}: {e}"[:300])
            log.warning("MongoDB not ready (%s), retrying in %.0fs", type(e).__name__, delay)
            await asyncio.sleep(delay)
            delay = min(delay * 2, max_delay)
