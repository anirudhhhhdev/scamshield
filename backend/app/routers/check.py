import asyncio
import re
from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from starlette.concurrency import run_in_threadpool

from ml.templates import ALL_CATEGORIES, CATEGORY_LABELS

from .. import ratelimit
from ..config import get_settings
from ..db import get_db
from ..schemas import CheckIn
from ..security import current_user, optional_user
from ..services import identifiers, safebrowsing
from ..services.analyzer import analyze
from ..services.classifier import get_model
from ..services.community import report_counts_or_none
from ..services.privacy import mask_result, mask_secrets

router = APIRouter(prefix="/api", tags=["check"])


async def run_analysis(body: CheckIn, include_demo: bool = False) -> dict:
    # cheap regex pass first so community counts can be fetched in one aggregation
    found = identifiers.extract(body.text)
    model = get_model()  # raises ModelUnavailable -> 503 before any work is queued
    counts, (listed, _) = await asyncio.gather(
        report_counts_or_none([(i["kind"], i["value"]) for i in found], include_demo),
        safebrowsing.check([i["raw"] for i in found if i["kind"] == "url"]))
    try:
        return await asyncio.wait_for(run_in_threadpool(analyze, body.text, body.sender, counts, model, listed),
                                      timeout=get_settings().inference_timeout_s)
    except TimeoutError:
        raise HTTPException(503, "Analysis timed out, please try again") from None


def _oid(value: str) -> ObjectId:
    try:
        return ObjectId(value)
    except (InvalidId, TypeError):
        raise HTTPException(404, "Not found") from None


def serialize(doc: dict, full: bool = False) -> dict:
    out = {
        "id": str(doc["_id"]),
        "text": doc["text"],
        "sender": doc.get("sender"),
        "score": doc["score"],
        "verdict": doc["verdict"],
        "category": doc["category"],
        "category_label": doc["result"]["category_label"],
        "status": doc.get("status", "decided"),
        "demo": bool(doc.get("demo", False)),
        "flags_hit": doc.get("flags_hit", []),
        "created_at": doc["created_at"].isoformat(),
    }
    if full:
        out["result"] = doc["result"]
    return out


@router.post("/check/analyze")
async def analyze_live(body: CheckIn, request: Request, user: dict | None = Depends(optional_user)):
    """Analyse without saving. Works without an account (B1): guests are limited per IP
    (20/minute, 300/day by default) and nothing is stored for them."""
    ip = ratelimit.client_ip(request)
    if user is None:
        ratelimit.enforce((ratelimit.GUEST_PER_MIN, ip), (ratelimit.GUEST_PER_DAY, ip))
    else:
        ratelimit.enforce((ratelimit.ANALYZE_PER_USER, str(user["_id"])), (ratelimit.ANALYZE_PER_IP, ip))
    return await run_analysis(body, bool(user and user.get("is_demo")))


@router.post("/checks", status_code=201)
async def create_check(body: CheckIn, request: Request, user: dict = Depends(current_user)):
    demo = bool(user.get("is_demo"))
    limits = [(ratelimit.SAVE_PER_USER, str(user["_id"])), (ratelimit.ANALYZE_PER_IP, ratelimit.client_ip(request))]
    if demo:
        limits.append((ratelimit.DEMO_WRITES, str(user["_id"])))
    ratelimit.enforce(*limits)
    result = await run_analysis(body, demo)
    stored = mask_secrets(body.text)  # B11: OTPs, card/account fragments and long numbers are masked
    result = mask_result(result, stored)
    doc = {
        "user_id": user["_id"],
        "text": stored,
        "sender": body.sender,
        "score": result["score"],
        "verdict": result["verdict"],
        "status": result["status"],
        "category": result["category"],
        "flags_hit": [f["id"] for f in result["flags"] if f["hit"]],
        "identifiers": [{"kind": i["kind"], "value": i["value"]} for i in result["identifiers"]],
        "result": result,
        "created_at": datetime.now(timezone.utc),
    }
    res = await get_db().checks.insert_one(doc)
    doc["_id"] = res.inserted_id
    return serialize(doc, full=True)


@router.get("/checks")
async def list_checks(
    user: dict = Depends(current_user),
    limit: int = Query(20, ge=1, le=50),
    cursor: str | None = None,
    verdict: str | None = Query(None, pattern="^(Safe|Suspicious|Scam)$"),
    category: str | None = None,
    q: str | None = Query(None, max_length=80),
):
    if category and category not in ALL_CATEGORIES:
        raise HTTPException(422, "Unknown category")
    base: dict = {"user_id": user["_id"]}
    if verdict:
        base["verdict"] = verdict
    if category:
        base["category"] = category
    if q and q.strip():
        base["text"] = {"$regex": re.escape(q.strip()), "$options": "i"}
    page = dict(base)
    if cursor:
        page["_id"] = {"$lt": _oid(cursor)}
    db = get_db()
    docs = await db.checks.find(page, {"result": 0}).sort("_id", -1).limit(limit + 1).to_list(limit + 1)
    has_more = len(docs) > limit
    docs = docs[:limit]
    total = await db.checks.count_documents(base)
    items = []
    for d in docs:
        d["result"] = {"category_label": CATEGORY_LABELS.get(d["category"], d["category"])}
        items.append(serialize(d))
    return {"items": items, "next_cursor": str(docs[-1]["_id"]) if has_more else None, "total": total}


@router.get("/checks/{check_id}")
async def get_check(check_id: str, user: dict = Depends(current_user)):
    doc = await get_db().checks.find_one({"_id": _oid(check_id), "user_id": user["_id"]})
    if not doc:
        raise HTTPException(404, "Check not found")
    return serialize(doc, full=True)


@router.delete("/checks", status_code=204)
async def delete_all_checks(user: dict = Depends(current_user)):
    """"Delete all my history" (B11)."""
    await get_db().checks.delete_many({"user_id": user["_id"]})


@router.delete("/checks/{check_id}", status_code=204)
async def delete_check(check_id: str, user: dict = Depends(current_user)):
    res = await get_db().checks.delete_one({"_id": _oid(check_id), "user_id": user["_id"]})
    if not res.deleted_count:
        raise HTTPException(404, "Check not found")
