"""Client IP detection and in-memory rate limiting.

Client IP (A5)
--------------
Never trust the *leftmost* X-Forwarded-For entry: the client writes it. Each proxy we trust
appends one entry on the right, so with `trusted_proxy_hops = N` the client IP is the N-th
entry from the right. N = 0 (the default outside production) ignores forwarded headers and
uses the TCP peer address. See docs/HOW_IT_WORKS.md ("Rate limiting and client IPs").

Rate limits (A7, A8)
--------------------
Sliding windows kept in a `cachetools.TTLCache`: entries expire after the window and the
cache has a hard size cap, so memory stays bounded however many keys attackers try. A
check never creates an entry; only a recorded hit does. This is per process and resets on
restart, which is fine for one Render instance (a multi-instance deployment would use Redis).
"""
from __future__ import annotations

import math
import threading
import time
from dataclasses import dataclass, field

from cachetools import TTLCache
from fastapi import HTTPException, Request

from .config import get_settings

MAX_KEYS = 20_000


def client_ip(request: Request) -> str:
    hops = get_settings().proxy_hops()
    peer = request.client.host if request.client else "unknown"
    if hops <= 0:
        return peer
    chain = [p.strip() for p in request.headers.get("x-forwarded-for", "").split(",") if p.strip()]
    if len(chain) < hops:  # header missing or shorter than the proxy chain: not via our proxies
        return peer
    return chain[-hops]


@dataclass
class Limit:
    name: str
    limit: int
    window_s: int
    message: str = "Too many requests. Please wait a moment and try again."
    _hits: TTLCache = field(init=False, repr=False)
    _lock: threading.Lock = field(init=False, repr=False, default_factory=threading.Lock)

    def __post_init__(self):
        self._hits = TTLCache(maxsize=MAX_KEYS, ttl=self.window_s)

    def _recent(self, key: str, now: float) -> list[float]:
        return [t for t in self._hits.get(key, ()) if now - t < self.window_s]

    def retry_after(self, key: str) -> int | None:
        """Seconds until `key` may try again, or None if it is under the limit (creates nothing)."""
        now = time.monotonic()
        with self._lock:
            recent = self._recent(key, now)
        if len(recent) < self.limit:
            return None
        return max(1, math.ceil(self.window_s - (now - recent[0])))

    def hit(self, key: str) -> None:
        now = time.monotonic()
        with self._lock:
            recent = self._recent(key, now)
            recent.append(now)
            self._hits[key] = recent[-self.limit:]  # re-insert refreshes the TTL

    def check_and_hit(self, key: str) -> None:
        wait = self.retry_after(key)
        if wait is not None:
            raise too_many(self.message, wait)
        self.hit(key)

    def count(self, key: str) -> int:
        with self._lock:
            return len(self._recent(key, time.monotonic()))

    def reset(self, key: str) -> None:
        with self._lock:
            self._hits.pop(key, None)

    def clear(self) -> None:
        with self._lock:
            self._hits.clear()

    def __len__(self) -> int:
        return len(self._hits)


def too_many(message: str, retry_after: int) -> HTTPException:
    return HTTPException(429, message, headers={"Retry-After": str(int(retry_after))})


def _s():
    return get_settings()


# A8: limits per IP and per user. Guests (B1) get their own, stricter limits.
REGISTER_PER_IP = Limit("register_ip", _s().register_per_hour, 3600,
                        "Too many sign-ups from your network. Please try again later.")
GUEST_PER_MIN = Limit("guest_min", _s().guest_checks_per_minute, 60,
                      "Too many checks. Please wait a minute, or sign in for a higher limit.")
GUEST_PER_DAY = Limit("guest_day", _s().guest_checks_per_day, 86400,
                      "Daily limit for checks without an account reached. Sign in to continue.")
ANALYZE_PER_USER = Limit("analyze_user", 60, 60)
ANALYZE_PER_IP = Limit("analyze_ip", 120, 60)
SAVE_PER_USER = Limit("save_user", 30, 60)
LOOKUP_PER_USER = Limit("lookup_user", 30, 60)
LOOKUP_PER_IP = Limit("lookup_ip", 60, 60)
REPORT_PER_USER_DAY = Limit("report_user_day", _s().reports_per_day, 86400,
                            "You have reached today's report limit. Thank you for helping - try again tomorrow.")
REPORT_PER_IP = Limit("report_ip", 30, 3600)
RESET_PER_IP = Limit("reset_ip", 10, 3600, "Too many password reset requests from your network. Try again later.")
RESET_PER_EMAIL = Limit("reset_email", 3, 3600)
DEMO_WRITES = Limit("demo_writes", _s().demo_writes_per_hour, 3600,
                    "The shared demo account is limited to a few new items per hour. Sign up for your own account.")

ALL = [REGISTER_PER_IP, GUEST_PER_MIN, GUEST_PER_DAY, ANALYZE_PER_USER, ANALYZE_PER_IP, SAVE_PER_USER,
       LOOKUP_PER_USER, LOOKUP_PER_IP, REPORT_PER_USER_DAY, REPORT_PER_IP, RESET_PER_IP, RESET_PER_EMAIL, DEMO_WRITES]


def enforce(*pairs: tuple[Limit, str]) -> None:
    """Check every (limit, key) first, then record a hit on all of them (all-or-nothing)."""
    waits = [(lim, lim.retry_after(key)) for lim, key in pairs]
    blocked = [(lim, w) for lim, w in waits if w is not None]
    if blocked:
        lim, w = max(blocked, key=lambda x: x[1])
        raise too_many(lim.message, w)
    for lim, key in pairs:
        lim.hit(key)


def reset_all() -> None:
    for lim in ALL:
        lim.clear()
