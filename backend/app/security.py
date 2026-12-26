from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from bson import ObjectId
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pymongo.errors import PyMongoError

from .config import get_settings
from .db import get_db

bearer = HTTPBearer(auto_error=False)


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode(), hashed.encode())
    except ValueError:  # e.g. password longer than bcrypt's 72-byte limit
        return False


def create_token(user_id: str, token_version: int = 0) -> str:
    """`tv` is the user's token_version: bumping it (log out everywhere, password change,
    account deletion) invalidates every token issued before (A10)."""
    s = get_settings()
    exp = datetime.now(timezone.utc) + timedelta(minutes=s.jwt_expire_minutes)
    return jwt.encode({"sub": user_id, "tv": token_version, "exp": exp}, s.jwt_secret, algorithm="HS256")


RESET_AUDIENCE = "password-reset"


def create_reset_token(user_id: str, token_version: int) -> str:
    """A reset link works once: using it bumps token_version, which this token carries. Its audience
    keeps it from working as a sign-in token, and a sign-in token from working as a reset."""
    s = get_settings()
    exp = datetime.now(timezone.utc) + timedelta(minutes=s.reset_expire_minutes)
    return jwt.encode({"sub": user_id, "tv": token_version, "exp": exp, "aud": RESET_AUDIENCE},
                      s.jwt_secret, algorithm="HS256")


def read_reset_token(token: str) -> tuple[ObjectId, int] | None:
    try:
        p = jwt.decode(token, get_settings().jwt_secret, algorithms=["HS256"], audience=RESET_AUDIENCE)
        return ObjectId(p["sub"]), int(p["tv"])
    except (jwt.PyJWTError, KeyError, TypeError, ValueError):
        return None


INVALID = "Invalid or expired session"


def _decode(token: str) -> dict:
    """Token problems (bad signature, expired, malformed) -> 401. Never a database call."""
    try:
        payload = jwt.decode(token, get_settings().jwt_secret, algorithms=["HS256"])
        payload["_oid"] = ObjectId(payload["sub"])
        return payload
    except (jwt.PyJWTError, KeyError, TypeError, ValueError):  # bson InvalidId is a ValueError
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, INVALID) from None


async def current_user(creds: HTTPAuthorizationCredentials | None = Depends(bearer)) -> dict:
    """401 only for a missing/bad token or a deleted user. A database outage raises PyMongoError,
    which the app turns into 503 - so the frontend does not log people out during an outage (A11)."""
    if creds is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Not authenticated")
    payload = _decode(creds.credentials)
    user = await get_db().users.find_one({"_id": payload["_oid"]})
    if not user or payload.get("tv", 0) != user.get("token_version", 0):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, INVALID)
    return user


async def optional_user(creds: HTTPAuthorizationCredentials | None = Depends(bearer)) -> dict | None:
    """Like current_user, but returns None for guests and for any invalid token."""
    if creds is None:
        return None
    try:
        return await current_user(creds)
    except HTTPException:
        return None
    except PyMongoError:
        return None
