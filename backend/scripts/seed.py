"""Seed (or reset) the DEMO account with ~45 days of sample activity ending today.

The same code runs inside the API: logging in as the demo user re-seeds automatically when the
data is older than DEMO_RESEED_HOURS (app/services/demo.py), so nobody has to run this against
Atlas by hand. Use it locally to (re)create the demo data on demand:

    python -m scripts.seed

Everything created is flagged demo (`users.is_demo`, `checks.demo`, `reports.demo`) and never
affects real users. Messages come from the SYNTHETIC generator plus a few hand-written examples.
"""
from __future__ import annotations

import asyncio

from app.db import close_client
from app.services import demo
from app.services.classifier import load_model


async def main() -> None:
    load_model()
    try:
        out = await demo.seed(seed_value=7)
    finally:
        await close_client()
    print(f"seeded {out['checks']} checks and {out['reports']} reports at {out['seeded_at']}")
    print(f"login: {demo.DEMO_EMAIL} / {demo.DEMO_PASSWORD}")


if __name__ == "__main__":
    asyncio.run(main())
