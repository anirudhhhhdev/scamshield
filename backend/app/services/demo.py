"""Demo account data, generated relative to *now* and refreshed automatically (A1, A2).

The demo account (demo@scamshield.app) is shared and public. Its data is rebuilt:
  - when someone logs in as the demo user (password or the one-click "Try the demo" button)
    and the data is older than DEMO_RESEED_HOURS (default 12): wipe + re-seed in the background;
  - by `python -m scripts.seed`, which calls the same code.

Everything created here is marked `demo: True` / `is_demo: True` and never affects real users
(see services/community.py). The messages come from the SYNTHETIC template generator plus a few
hand-written examples - they are not real user activity.
"""
from __future__ import annotations

import asyncio
import logging
import os
import random
import struct
from datetime import datetime, timedelta, timezone

from bson import ObjectId
from starlette.concurrency import run_in_threadpool

from ml.data.synthetic import fill
from ml.templates import SAFE_CATEGORIES, SCAM_CATEGORIES, TEMPLATES

from ..config import get_settings
from ..db import get_db
from ..security import hash_password
from . import community, identifiers
from .analyzer import analyze
from .classifier import ModelUnavailable, get_model
from .privacy import mask_result, mask_secrets

log = logging.getLogger("scamshield.demo")
DEMO_EMAIL = "demo@scamshield.app"
DEMO_PASSWORD = "demo1234"
DEMO_NAME = "Priya (demo)"
DAYS = 45
REPORTED = [  # (kind, value, category, n_reporters) - made-up identifiers
    ("phone", "9123456780", "kyc_bank", 7),
    ("upi", "sbi.refund24@ybl", "upi_collect", 6),
    ("url", "hdfc-kyc-update.xyz/login", "kyc_bank", 5),
    ("phone", "8800112233", "electricity_bill", 5),
    ("upi", "helpdesk.paytm@axl", "upi_collect", 4),
    ("url", "bit.ly/3kycupd", "kyc_bank", 3),
    ("phone", "7011223344", "job_task", 3),
    ("url", "indiapost-track.top", "delivery_courier", 2),
    ("upi", "cashback786@okicici", "lottery_prize", 2),
    ("phone", "9988776655", "sextortion_threat", 1),
]
DEMO_MESSAGES = [  # hand-written; they use reported identifiers so the demo shows community flags
    ("Dear customer your SBI YONO is blocked. Call KYC desk 9123456780 now to reactivate.", "9123456780"),
    ("Refund of Rs 2,499 approved. Accept collect request from sbi.refund24@ybl to receive.", None),
    ("Bijli bill update nahi hua, aaj raat 9:30 connection kat jayega. Contact 8800112233", "8800112233"),
    ("HDFC: your netbanking is on hold. Verify at https://hdfc-kyc-update.xyz/login", "VK-HDFCKY"),
]
BORDERLINE = [  # ambiguous hand-written messages
    ("Hi, this is Rohit from the courier office. Your parcel is here, call me on 7011223344", None),
    ("Your electricity bill is due tomorrow. Pay quickly using bit.ly/pay-bill24", None),
    ("Hello dear, I got your number from a friend. Are you interested in a part time opportunity?", "+91 9812012345"),
    ("Sir please send the OTP, I am the delivery boy standing at your gate", None),
    ("Congratulations! You are selected for a free gift. Visit our store to collect.", None),
    ("Dear customer, kindly update your details at the nearest branch to avoid inconvenience.", "+91 9876512345"),
    ("Your Amazon refund is pending. Reply with your UPI ID to receive it.", None),
    ("Bhai urgent hai, 2000 bhej de na abhi, kal wapas kar dunga", "+91 9123412345"),
]
_lock = asyncio.Lock()


def oid_at(dt: datetime) -> ObjectId:
    """ObjectId whose timestamp matches `dt`, so _id order == created_at order."""
    return ObjectId(struct.pack(">I", int(dt.timestamp())) + os.urandom(8))


def sample_messages(rnd: random.Random, n_generated: int = 70) -> list[tuple[str, str | None]]:
    samples: list[tuple[str, str | None]] = list(DEMO_MESSAGES) + BORDERLINE
    for _ in range(n_generated):
        cat = rnd.choice(SAFE_CATEGORIES) if rnd.random() < 0.45 else rnd.choice(SCAM_CATEGORIES)
        text = fill(rnd, rnd.choice(TEMPLATES[cat]))
        sender = None
        if rnd.random() < 0.6:
            sender = (rnd.choice(["VM-", "AD-", "JD-", "BZ-"]) + rnd.choice(["HDFCBK", "SBIINB", "AMAZON", "SWIGGY", "ICICIT"])
                      if cat in SAFE_CATEGORIES else "+91 " + rnd.choice("6789") + "".join(rnd.choices("0123456789", k=9)))
        samples.append((text, sender))
    return samples


def timestamps(rnd: random.Random, n: int, now: datetime) -> list[datetime]:
    """n times in the last DAYS days, denser near today; the first few are always today."""
    out = []
    for i in range(n):
        if i < 6:
            ago = timedelta(minutes=rnd.randint(5, 8 * 60))  # today (or the last few hours)
        else:
            ago = timedelta(days=rnd.betavariate(1.0, 1.4) * (DAYS - 0.5), minutes=rnd.randint(0, 600))
        out.append(now - ago)
    return out


async def ensure_demo_user() -> dict:
    db = get_db()
    u = await db.users.find_one({"email": DEMO_EMAIL})
    if u:
        return u
    doc = {"name": DEMO_NAME, "email": DEMO_EMAIL, "is_demo": True, "password_hash": hash_password(DEMO_PASSWORD),
           "created_at": datetime.now(timezone.utc) - timedelta(days=DAYS + 5), "demo_seeded_at": None}
    try:
        doc["_id"] = (await db.users.insert_one(doc)).inserted_id
        return doc
    except Exception:  # noqa: BLE001 - another request created it first
        return await db.users.find_one({"email": DEMO_EMAIL})


def is_stale(user: dict, now: datetime | None = None) -> bool:
    now = now or datetime.now(timezone.utc)
    seeded = user.get("demo_seeded_at")
    return seeded is None or now - seeded > timedelta(hours=get_settings().demo_reseed_hours)


async def seed(seed_value: int | None = None) -> dict:
    """Wipe and rebuild the demo data. Returns a small summary."""
    async with _lock:
        db = get_db()
        now = datetime.now(timezone.utc)
        rnd = random.Random(seed_value if seed_value is not None else int(now.timestamp()) // 3600)
        demo = await ensure_demo_user()
        demo_id = demo["_id"]
        await db.checks.delete_many({"user_id": demo_id})
        await db.reports.delete_many({"user_id": demo_id})
        await db.users.update_one({"_id": demo_id}, {"$set": {"is_demo": True, "name": DEMO_NAME}})

        reporter_ids = []
        for i in range(1, 8):
            email = f"reporter{i}@scamshield.app"
            u = await db.users.find_one({"email": email})
            if u:
                uid = u["_id"]
                await db.reports.delete_many({"user_id": uid})
            else:
                uid = (await db.users.insert_one({
                    "name": f"Demo reporter {i}", "email": email, "is_demo": True,
                    "password_hash": hash_password(os.urandom(12).hex()),
                    "created_at": now - timedelta(days=DAYS + 10)})).inserted_id
            reporter_ids.append(uid)
        reports = []
        for kind, value, cat, n in REPORTED:
            for uid in reporter_ids[:n]:
                when = now - timedelta(days=rnd.uniform(0, DAYS - 2))
                reports.append({"_id": oid_at(when), "user_id": uid, "kind": kind, "value": value, "category": cat,
                                "note": None, "demo": True, "eligible": False, "created_at": when})
        for kind, value, cat, _ in REPORTED[:3]:  # the demo user has reported a few too
            when = now - timedelta(days=rnd.uniform(1, 20))
            reports.append({"_id": oid_at(when), "user_id": demo_id, "kind": kind, "value": value, "category": cat,
                            "note": "Got this on WhatsApp", "demo": True, "eligible": False, "created_at": when})
        await db.reports.insert_many(reports)
        for kind, value, _, _ in REPORTED:
            community.forget(kind, value)

        n_checks = 0
        try:
            model = get_model()
        except ModelUnavailable:
            model = None  # no model: keep the reports, skip the checks
        if model is not None:
            counts: dict[tuple[str, str], int] = {}
            for r in reports:
                counts[(r["kind"], r["value"])] = counts.get((r["kind"], r["value"]), 0) + 1
            samples = sample_messages(rnd)
            times = timestamps(rnd, len(samples), now)

            def build() -> list[dict]:
                docs = []
                for (text, sender), when in zip(samples, times, strict=False):
                    pairs = {(x["kind"], x["value"]) for x in identifiers.extract(text)}
                    result = analyze(text, sender, {p: counts[p] for p in pairs if p in counts}, model)
                    stored = mask_secrets(text)
                    result = mask_result(result, stored)
                    docs.append({
                        "_id": oid_at(when), "user_id": demo_id, "text": stored, "sender": sender,
                        "score": result["score"], "verdict": result["verdict"], "status": result["status"],
                        "category": result["category"], "demo": True,
                        "flags_hit": [f["id"] for f in result["flags"] if f["hit"]],
                        "identifiers": [{"kind": x["kind"], "value": x["value"]} for x in result["identifiers"]],
                        "result": result, "created_at": when,
                    })
                return docs

            docs = await run_in_threadpool(build)
            await db.checks.insert_many(docs)
            n_checks = len(docs)
        await db.users.update_one({"_id": demo_id}, {"$set": {"demo_seeded_at": now}})
        log.info("demo seeded: %d checks, %d reports", n_checks, len(reports))
        return {"checks": n_checks, "reports": len(reports), "seeded_at": now.isoformat()}


_task: asyncio.Task | None = None


def refresh_in_background(user: dict) -> bool:
    """Start a re-seed if the demo data is stale and none is running. Returns True if started."""
    global _task
    if not user.get("is_demo") or user.get("email") != DEMO_EMAIL or not is_stale(user):
        return False
    if _task is not None and not _task.done():
        return False

    async def run():
        try:
            await seed()
        except Exception:  # noqa: BLE001 - never crash the request that triggered it
            log.exception("demo re-seed failed")

    _task = asyncio.create_task(run())
    return True
