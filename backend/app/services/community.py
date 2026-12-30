"""Community report lookups (async, Mongo) with abuse protection (B10, A2).

A report *counts* only if, when it was made,
  - the reporter's account was at least `MIN_ACCOUNT_AGE` old (throwaway accounts do not count),
  - the reporter was not the demo account (or a seeded demo reporter),
and the identifier has not been hidden by an admin. The `eligible` flag is stored on each report
at insert time. Counted reports affect message scores only from `MIN_REPORTERS` independent
reporters on (see analyzer.community_component), and lookups label them "unverified".

The demo account sees demo reports too, so the demo still shows community flags, but they never
reach real users' scores, lookups or the "most reported" list.
"""
from __future__ import annotations

import asyncio
import logging
import re
from datetime import timedelta

from cachetools import TTLCache
from pymongo.errors import PyMongoError

from ..db import get_db

log = logging.getLogger("scamshield")

LOOKUP_TIMEOUT_S = 1.5  # reports are an extra: a slow or missing database must not hold up a check
MIN_ACCOUNT_AGE = timedelta(hours=24)
MIN_REPORTERS = 3  # independent counted reporters before a report changes a message score
_cache: TTLCache = TTLCache(maxsize=5000, ttl=60)  # (include_demo, kind, value) -> count  (B12)


def is_eligible(user: dict, now) -> bool:
    if user.get("is_demo"):
        return False
    created = user.get("created_at")
    return created is not None and now - created >= MIN_ACCOUNT_AGE


def _match(include_demo: bool) -> dict:
    # demo view: eligible reports + demo reports; everyone else: eligible reports only
    return {"$or": [{"eligible": True}, {"demo": True}]} if include_demo else {"eligible": True}


async def hidden(pairs: list[tuple[str, str]]) -> set[tuple[str, str]]:
    if not pairs:
        return set()
    docs = get_db().moderation.find({"$or": [{"kind": k, "value": v} for k, v in pairs], "hidden": True})
    return {(d["kind"], d["value"]) async for d in docs}


async def report_counts(pairs: list[tuple[str, str]], include_demo: bool = False) -> dict[tuple[str, str], int]:
    """Counted reporters per (kind, value). The unique (user_id, kind, value) index means
    one document == one user, so counting documents counts distinct users. Cached for 60 s,
    so live analysis while typing does not re-run the aggregation (B12)."""
    pairs = list({p for p in pairs if p[1]})
    out: dict[tuple[str, str], int] = {}
    todo = []
    for p in pairs:
        key = (include_demo, *p)
        if key in _cache:
            if _cache[key]:
                out[p] = _cache[key]
        else:
            todo.append(p)
    if not todo:
        return out
    pipeline = [
        {"$match": {"$and": [{"$or": [{"kind": k, "value": v} for k, v in todo]}, _match(include_demo)]}},
        {"$group": {"_id": {"kind": "$kind", "value": "$value"}, "n": {"$sum": 1}}},
    ]
    fresh = {}
    async for row in get_db().reports.aggregate(pipeline):
        fresh[(row["_id"]["kind"], row["_id"]["value"])] = row["n"]
    for p in await hidden(list(fresh)):
        fresh.pop(p, None)
    for p in todo:
        _cache[(include_demo, *p)] = fresh.get(p, 0)
    out.update(fresh)
    return out


async def report_counts_or_none(pairs: list[tuple[str, str]], include_demo: bool = False) -> dict[tuple[str, str], int]:
    """`report_counts`, but a database outage means "no known reports" instead of an error, so the
    model and the rules still answer."""
    try:
        return await asyncio.wait_for(report_counts(pairs, include_demo), LOOKUP_TIMEOUT_S)
    except (PyMongoError, TimeoutError) as e:
        log.warning("community reports skipped: %s", type(e).__name__)
        return {}


def forget(kind: str, value: str) -> None:
    """Drop cached counts after a report is added, deleted or hidden."""
    for demo in (False, True):
        _cache.pop((demo, kind, value), None)


def clear_cache() -> None:
    _cache.clear()


async def report_summary_or_none(kind: str, value: str, include_demo: bool = False) -> dict:
    """`report_summary` that says "unavailable" during a database outage."""
    try:
        return await asyncio.wait_for(report_summary(kind, value, include_demo), LOOKUP_TIMEOUT_S)
    except (PyMongoError, TimeoutError) as e:
        log.warning("community reports skipped: %s", type(e).__name__)
        return {"count": 0, "categories": [], "last_reported": None, "unavailable": True}


async def report_summary(kind: str, value: str, include_demo: bool = False) -> dict:
    if (kind, value) in await hidden([(kind, value)]):
        return {"count": 0, "categories": [], "last_reported": None, "hidden": True}
    pipeline = [
        {"$match": {"kind": kind, "value": value} | _match(include_demo)},
        {"$group": {"_id": "$category", "n": {"$sum": 1}, "last": {"$max": "$created_at"}}},
        {"$sort": {"n": -1}},
    ]
    rows = [r async for r in get_db().reports.aggregate(pipeline)]
    return {
        "count": sum(r["n"] for r in rows),
        "categories": [{"category": r["_id"], "n": r["n"]} for r in rows],
        "last_reported": max((r["last"] for r in rows), default=None),
    }


def report_severity(n: int) -> str:
    """1-2 unverified reports are only information; risk grows with independent reporters."""
    if n >= 5:
        return "high"
    if n >= MIN_REPORTERS:
        return "medium"
    return "info" if n > 0 else "none"


def report_label(n: int) -> str:
    return f"Reported by {n} user{'s' if n != 1 else ''} (unverified)"


def mask_phone(value: str) -> str:
    """98xxxxxx10 - enough to recognise a number you were sent, not enough to harvest it."""
    return value[:2] + "x" * (len(value) - 4) + value[-2:] if re.fullmatch(r"\d{10}", value) else value


async def top_identifiers(limit: int, include_demo: bool = False) -> list[dict]:
    """Most reported links and UPI IDs. Phone numbers are left out of this public list (privacy):
    a 'most reported' list of phone numbers would expose people's numbers on others' say-so."""
    pipeline = [
        {"$match": {"kind": {"$in": ["url", "upi"]}} | _match(include_demo)},
        {"$group": {"_id": {"kind": "$kind", "value": "$value"}, "reports": {"$sum": 1},
                    "categories": {"$push": "$category"}, "last": {"$max": "$created_at"},
                    "demo_only": {"$min": {"$ifNull": ["$demo", False]}}}},
        {"$sort": {"reports": -1, "last": -1}},
        {"$limit": limit * 2},
    ]
    rows = [r async for r in get_db().reports.aggregate(pipeline)]
    hide = await hidden([(r["_id"]["kind"], r["_id"]["value"]) for r in rows])
    out = []
    for r in rows:
        key = (r["_id"]["kind"], r["_id"]["value"])
        if key in hide:
            continue
        cats = r["categories"]
        out.append({"kind": key[0], "value": key[1], "reports": r["reports"],
                    "category": max(set(cats), key=cats.count) if cats else "other", "last_reported": r["last"].isoformat(),
                    "demo_only": bool(r["demo_only"]), "verified": False})
    return out[:limit]
