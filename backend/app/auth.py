import math
import time
from datetime import datetime, timezone

from cachetools import TTLCache

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, EmailStr, Field, field_validator
from pymongo.errors import DuplicateKeyError

from .config import get_settings
from .db import get_db
from .ratelimit import MAX_KEYS, REGISTER_PER_IP, Limit, client_ip, enforce, too_many
from .security import create_token, current_user, hash_password, verify_password

router = APIRouter(prefix="/api/auth", tags=["auth"])


class RegisterIn(BaseModel):
    name: str = Field(min_length=1, max_length=60)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

    @field_validator("password")
    @classmethod
    def bcrypt_limit(cls, v: str) -> str:
        if len(v.encode()) > 72:
            raise ValueError("Password is too long. Use at most 72 bytes - emoji and non-English letters "
                             "take 2-4 bytes each, so try a shorter password")
        return v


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
        raise HTTPException(409, "An account with this email already exists")
    doc["_id"] = res.inserted_id
    return {"token": create_token(str(res.inserted_id)), "user": public_user(doc)}


@router.post("/login")
async def login(body: LoginIn, request: Request):
    email, ip = body.email.lower(), client_ip(request)
    limiter.check(email, ip)
    u = await get_db().users.find_one({"email": email})
    if not u or not verify_password(body.password, u["password_hash"]):
        limiter.fail(email, ip)
        raise HTTPException(401, "Incorrect email or password")
    limiter.success(email, ip)
    return {"token": create_token(str(u["_id"])), "user": public_user(u)}


@router.get("/me")
async def me(user: dict = Depends(current_user)):
    return public_user(user)
