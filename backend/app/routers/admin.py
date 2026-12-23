"""Admin-only endpoints, gated by the ADMIN_EMAILS setting (B10, A5)."""
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field

from ..config import get_settings
from ..db import get_db
from ..ratelimit import client_ip
from ..schemas import Kind
from ..security import current_user
from ..services import community, identifiers

router = APIRouter(prefix="/api/admin", tags=["admin"])


async def admin_user(user: dict = Depends(current_user)) -> dict:
    if user["email"] not in get_settings().admins():
        raise HTTPException(403, "Admins only")
    return user


class ModerationIn(BaseModel):
    kind: Kind
    value: str = Field(min_length=3, max_length=500)
    hidden: bool = True
    reason: str | None = Field(default=None, max_length=200)


@router.post("/moderation")
async def moderate(body: ModerationIn, admin: dict = Depends(admin_user)):
    """Hide (or un-hide) an identifier: its reports stop counting anywhere."""
    value = identifiers.normalize(body.kind, body.value)
    if not value:
        raise HTTPException(422, f"That does not look like a valid {body.kind}")
    await get_db().moderation.update_one(
        {"kind": body.kind, "value": value},
        {"$set": {"hidden": body.hidden, "reason": body.reason, "by": admin["_id"],
                  "updated_at": datetime.now(timezone.utc)}}, upsert=True)
    community.forget(body.kind, value)
    return {"kind": body.kind, "value": value, "hidden": body.hidden}


@router.get("/ip-debug")
async def ip_debug(request: Request, admin: dict = Depends(admin_user)):
    """Shows how the client IP is derived, to set TRUSTED_PROXY_HOPS after a deploy (see docs/DEPLOYMENT.md)."""
    chain = [p.strip() for p in request.headers.get("x-forwarded-for", "").split(",") if p.strip()]
    return {"x_forwarded_for_entries": len(chain), "x_forwarded_for": chain,
            "peer": request.client.host if request.client else None,
            "trusted_proxy_hops": get_settings().proxy_hops(), "client_ip_used": client_ip(request)}
