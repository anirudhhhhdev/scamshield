from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pymongo.errors import DuplicateKeyError

from .. import ratelimit
from ..db import get_db
from ..schemas import ReportIn
from ..security import current_user
from ..services import community, identifiers
from ..services.community import is_eligible, report_summary

router = APIRouter(prefix="/api/reports", tags=["reports"])


def serialize(d: dict) -> dict:
    return {"id": str(d["_id"]), "kind": d["kind"], "value": d["value"], "category": d["category"],
            "note": d.get("note"), "created_at": d["created_at"].isoformat()}


def demo_limits(user: dict) -> list:
    """A2: the shared demo account may add only a few items per hour."""
    return [(ratelimit.DEMO_WRITES, str(user["_id"]))] if user.get("is_demo") else []


@router.post("", status_code=201)
async def create_report(body: ReportIn, request: Request, user: dict = Depends(current_user)):
    value = identifiers.normalize(body.kind, body.value)
    if not value:
        raise HTTPException(422, f"That does not look like a valid {body.kind}")
    if await get_db().reports.find_one({"user_id": user["_id"], "kind": body.kind, "value": value}, {"_id": 1}):
        raise HTTPException(409, "You have already reported this")
    ratelimit.enforce((ratelimit.REPORT_PER_USER_DAY, str(user["_id"])),
                      (ratelimit.REPORT_PER_IP, ratelimit.client_ip(request)), *demo_limits(user))
    now = datetime.now(timezone.utc)
    doc = {"user_id": user["_id"], "kind": body.kind, "value": value, "category": body.category,
           "note": (body.note or "").strip() or None, "created_at": now,
           # B10: only reports from accounts >= 24 h old that are not demo accounts ever count
           "eligible": is_eligible(user, now), "demo": bool(user.get("is_demo"))}
    try:
        res = await get_db().reports.insert_one(doc)
    except DuplicateKeyError:
        raise HTTPException(409, "You have already reported this") from None
    community.forget(body.kind, value)
    doc["_id"] = res.inserted_id
    return serialize(doc) | {"counts": doc["eligible"],
                             "summary": await report_summary(body.kind, value, bool(user.get("is_demo")))}


@router.get("")
async def my_reports(user: dict = Depends(current_user), limit: int = Query(20, ge=1, le=50),
                     cursor: str | None = None):
    q: dict = {"user_id": user["_id"]}
    if cursor:
        try:
            q["_id"] = {"$lt": ObjectId(cursor)}
        except InvalidId:
            raise HTTPException(422, "Bad cursor") from None
    docs = await get_db().reports.find(q).sort("_id", -1).limit(limit + 1).to_list(limit + 1)
    more = len(docs) > limit
    docs = docs[:limit]
    # attach counted reports for the page in one aggregation
    counts = await community.report_counts([(d["kind"], d["value"]) for d in docs], bool(user.get("is_demo")))
    return {"items": [serialize(d) | {"total_reports": counts.get((d["kind"], d["value"]), 0),
                                      "counts": bool(d.get("eligible"))} for d in docs],
            "next_cursor": str(docs[-1]["_id"]) if more else None}


@router.delete("/{report_id}", status_code=204)
async def delete_report(report_id: str, user: dict = Depends(current_user)):
    try:
        oid = ObjectId(report_id)
    except InvalidId:
        raise HTTPException(404, "Report not found") from None
    doc = await get_db().reports.find_one_and_delete({"_id": oid, "user_id": user["_id"]})
    if not doc:
        raise HTTPException(404, "Report not found")
    community.forget(doc["kind"], doc["value"])


@router.get("/top")
async def top_reported(user: dict = Depends(current_user), limit: int = Query(8, ge=1, le=25)):
    return {"items": await community.top_identifiers(limit, bool(user.get("is_demo")))}
