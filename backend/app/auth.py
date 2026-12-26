import logging
import math
import time
from datetime import datetime, timezone

from cachetools import TTLCache
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request
from pydantic import BaseModel, EmailStr, Field, field_validator
from pymongo.errors import DuplicateKeyError, PyMongoError
from starlette.concurrency import run_in_threadpool

from .config import get_settings
from .db import get_db
from .ratelimit import (
    MAX_KEYS,
    REGISTER_PER_IP,
    RESET_PER_EMAIL,
    RESET_PER_IP,
    Limit,
    client_ip,
    enforce,
    too_many,
)
from .security import (
    create_reset_token,
    create_token,
    current_user,
    hash_password,
    read_reset_token,
    verify_password,
)
from .services import demo, mailer, safebrowsing
from .services.outbound import OutboundError

log = logging.getLogger("scamshield.auth")

router = APIRouter(prefix="/api/auth", tags=["auth"])


class RegisterIn(BaseModel):
    name: str = Field(min_length=1, max_length=60)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

    @field_validator("password")
    @classmethod
    def bcrypt_limit(cls, v: str) -> str:
        return _bcrypt_limit(v)


def _bcrypt_limit(v: str) -> str:
    if len(v.encode()) > 72:
        raise ValueError("Password is too long. Use at most 72 bytes - emoji and non-English letters "
                         "take 2-4 bytes each, so try a shorter password")
    return v


class ChangePasswordIn(BaseModel):
    current_password: str = Field(max_length=128)
    new_password: str = Field(min_length=8, max_length=128)

    @field_validator("new_password")
    @classmethod
    def bcrypt_limit(cls, v: str) -> str:
        return _bcrypt_limit(v)


class ForgotPasswordIn(BaseModel):
    email: EmailStr


class ResetPasswordIn(BaseModel):
    token: str = Field(max_length=1000)
    new_password: str = Field(min_length=8, max_length=128)

    @field_validator("new_password")
    @classmethod
    def bcrypt_limit(cls, v: str) -> str:
        return _bcrypt_limit(v)


class DeleteAccountIn(BaseModel):
    password: str = Field(max_length=128)
    confirm: str = Field(description='Must be the word "DELETE"')


class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(max_length=128)


class LoginLimiter:
    """Failed-login throttling (A5-A7). See docs/HOW_IT_WORKS.md for the trade-off.

    - per (email, IP): after `login_max_attempts` failures in `login_window_s`, that pair gets 429.
      Other IPs (e.g. the real owner) are not blocked by it.
    - per email, any IP: after `login_email_free_failures` failures, every further attempt must wait
      a delay that doubles with each failure, capped at `login_email_max_delay_s` - slows a
      distributed guesser to about one guess per 30 s per account without locking the owner out.
    Both live in bounded TTL caches, and only failures create entries."""

    def __init__(self):
        s = get_settings()
        self.pair = Limit("login_pair", s.login_max_attempts, s.login_window_s,
                          "Too many failed sign-in attempts. Try again later.")
        self.email = TTLCache(maxsize=MAX_KEYS, ttl=s.login_window_s * 3)  # email -> (failures, last_fail)

    def delay(self, n_failures: int) -> int:
        s = get_settings()
        extra = n_failures - s.login_email_free_failures
        return 0 if extra < 0 else min(2 ** extra, s.login_email_max_delay_s)

    def check(self, email: str, ip: str) -> None:
        wait = self.pair.retry_after(f"{email}|{ip}")
        if wait is not None:
            raise too_many(self.pair.message, wait)
        n, last = self.email.get(email, (0, 0.0))
        remaining = self.delay(n) - (time.monotonic() - last)
        if n and remaining > 0:
            raise too_many("Too many failed sign-in attempts for this account. "
                           f"Please wait {math.ceil(remaining)} seconds and try again.", math.ceil(remaining))

    def fail(self, email: str, ip: str) -> None:
        self.pair.hit(f"{email}|{ip}")
        n, _ = self.email.get(email, (0, 0.0))
        self.email[email] = (n + 1, time.monotonic())

    def success(self, email: str, ip: str) -> None:
        self.pair.reset(f"{email}|{ip}")
        self.email.pop(email, None)

    def clear(self) -> None:
        self.pair.clear()
        self.email.clear()

    def __len__(self) -> int:
        return len(self.pair) + len(self.email)


limiter = LoginLimiter()


def public_user(u: dict) -> dict:
    return {"id": str(u["_id"]), "name": u["name"], "email": u["email"], "is_demo": bool(u.get("is_demo", False))}


@router.post("/register", status_code=201)
async def register(body: RegisterIn, request: Request):
    enforce((REGISTER_PER_IP, client_ip(request)))
    doc = {
        "name": body.name.strip(),
        "email": body.email.lower(),
        "password_hash": hash_password(body.password),
        "created_at": datetime.now(timezone.utc),
    }
    try:
        res = await get_db().users.insert_one(doc)
    except DuplicateKeyError:
        raise HTTPException(409, "An account with this email already exists") from None
    doc["_id"] = res.inserted_id
    return {"token": create_token(str(res.inserted_id), 0), "user": public_user(doc)}


@router.post("/login")
async def login(body: LoginIn, request: Request):
    email, ip = body.email.lower(), client_ip(request)
    limiter.check(email, ip)
    u = await get_db().users.find_one({"email": email})
    if not u or not verify_password(body.password, u["password_hash"]):
        limiter.fail(email, ip)
        raise HTTPException(401, "Incorrect email or password")
    limiter.success(email, ip)
    refreshing = demo.refresh_in_background(u)  # A1: stale demo data is rebuilt after login
    return {"token": create_token(str(u["_id"]), u.get("token_version", 0)), "user": public_user(u),
            "demo_refreshing": refreshing}


DEMO_LOGINS_PER_IP = Limit("demo_login_ip", 30, 3600, "Too many demo sign-ins from your network. Try again later.")


@router.post("/demo")
async def demo_login(request: Request):
    """One-click "Try the demo": signs in as the shared demo account without typing a password (A4).
    The first time ever it seeds the data before answering; later, stale data is refreshed in the
    background."""
    enforce((DEMO_LOGINS_PER_IP, client_ip(request)))
    u = await demo.ensure_demo_user()
    if u.get("demo_seeded_at") is None:
        await demo.seed()
        refreshing = False
    else:
        refreshing = demo.refresh_in_background(u)
    return {"token": create_token(str(u["_id"]), u.get("token_version", 0)), "user": public_user(u),
            "demo_refreshing": refreshing}


@router.get("/me")
async def me(user: dict = Depends(current_user)):
    return public_user(user)


def _not_demo(user: dict) -> None:
    if user.get("is_demo"):
        raise HTTPException(403, "The shared demo account cannot be changed. Sign up for your own account.")


async def _bump_token_version(user: dict) -> int:
    res = await get_db().users.find_one_and_update({"_id": user["_id"]}, {"$inc": {"token_version": 1}},
                                                   projection={"token_version": 1}, return_document=True)
    return res["token_version"]


@router.post("/change-password")
async def change_password(body: ChangePasswordIn, request: Request, user: dict = Depends(current_user)):
    """Signs out every other session (token_version + 1) and returns a fresh token for this one."""
    _not_demo(user)
    ip = client_ip(request)
    limiter.check(user["email"], ip)
    if not verify_password(body.current_password, user["password_hash"]):
        limiter.fail(user["email"], ip)
        raise HTTPException(400, "Your current password is not correct")
    await get_db().users.update_one({"_id": user["_id"]}, {"$set": {"password_hash": hash_password(body.new_password)}})
    tv = await _bump_token_version(user)
    return {"token": create_token(str(user["_id"]), tv), "user": public_user(user)}


@router.get("/features")
async def features():
    """Which optional features have their keys, so the website only offers what works."""
    return {"password_reset": mailer.enabled(), "safe_browsing": safebrowsing.enabled()}


async def _email_reset_link(email: str) -> None:
    """Runs after the response, so neither its answer nor its timing shows whether an account exists."""
    try:
        u = await get_db().users.find_one({"email": email})
        if u and not u.get("is_demo"):
            await run_in_threadpool(mailer.send_reset, email, create_reset_token(str(u["_id"]), u.get("token_version", 0)))
    except (OutboundError, PyMongoError) as e:
        # never the address or the link
        log.error("password reset e-mail not sent: %s", e if isinstance(e, OutboundError) else type(e).__name__)


@router.post("/forgot-password", status_code=202)
async def forgot_password(body: ForgotPasswordIn, request: Request, tasks: BackgroundTasks):
    if not mailer.enabled():
        raise HTTPException(503, "Password reset by e-mail is not available yet")
    enforce((RESET_PER_IP, client_ip(request)))
    email = body.email.lower()
    if RESET_PER_EMAIL.retry_after(email) is None:  # over the limit: same answer, no e-mail
        RESET_PER_EMAIL.hit(email)
        tasks.add_task(_email_reset_link, email)
    return {"detail": "If an account exists for this address, a reset link is on its way."}


@router.post("/reset-password", status_code=204)
async def reset_password(body: ResetPasswordIn, request: Request):
    """Sets a new password from an e-mailed link and signs out every session."""
    enforce((RESET_PER_IP, client_ip(request)))
    claims = read_reset_token(body.token)
    user = None
    if claims:
        uid, tv = claims
        # matching token_version in the update itself means two uses of one link cannot both succeed
        user = await get_db().users.find_one_and_update(
            {"_id": uid, "token_version": tv if tv else {"$in": [0, None]}, "is_demo": {"$ne": True}},
            {"$set": {"password_hash": hash_password(body.new_password)}, "$inc": {"token_version": 1}})
    if user is None:
        raise HTTPException(400, "This reset link has expired or was already used. Please ask for a new one.")
    limiter.success(user["email"], client_ip(request))


@router.post("/logout-all", status_code=204)
async def logout_everywhere(user: dict = Depends(current_user)):
    """Invalidates every token for this account, including the one used for this request."""
    _not_demo(user)
    await _bump_token_version(user)


@router.delete("/me", status_code=204)
async def delete_account(body: DeleteAccountIn, request: Request, user: dict = Depends(current_user)):
    """Deletes the account and everything it owns: saved checks and community reports."""
    _not_demo(user)
    if body.confirm != "DELETE":
        raise HTTPException(422, 'Type DELETE to confirm')
    ip = client_ip(request)
    limiter.check(user["email"], ip)
    if not verify_password(body.password, user["password_hash"]):
        limiter.fail(user["email"], ip)
        raise HTTPException(400, "Your password is not correct")
    db = get_db()
    await _bump_token_version(user)  # any token still out there stops working even mid-deletion
    await db.checks.delete_many({"user_id": user["_id"]})
    reports = await db.reports.find({"user_id": user["_id"]}, {"kind": 1, "value": 1}).to_list(None)
    await db.reports.delete_many({"user_id": user["_id"]})
    from .services.community import forget
    for r in reports:
        forget(r["kind"], r["value"])
    await db.users.delete_one({"_id": user["_id"]})


@router.get("/me/export")
async def export_my_data(user: dict = Depends(current_user)):
    """Everything stored about this account, as JSON ("Download my data")."""
    db = get_db()
    checks = await db.checks.find({"user_id": user["_id"]}).sort("_id", -1).to_list(None)
    reports = await db.reports.find({"user_id": user["_id"]}).sort("_id", -1).to_list(None)

    def clean(d: dict) -> dict:
        out = {k: v for k, v in d.items() if k not in ("user_id", "password_hash")}
        out["id"] = str(out.pop("_id"))
        for k, v in out.items():
            if isinstance(v, datetime):
                out[k] = v.isoformat()
        return out

    return {"exported_at": datetime.now(timezone.utc).isoformat(),
            "account": clean(dict(user)), "checks": [clean(c) for c in checks],
            "reports": [clean(r) for r in reports]}
