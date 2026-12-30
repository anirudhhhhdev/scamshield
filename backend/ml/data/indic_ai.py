"""Third-party, AI-WRITTEN Indian messages (English, Hinglish, Hindi and others). Evaluation only.

https://huggingface.co/datasets/Ridham115/indian-scam-sms-synthetic-audited - CC BY 4.0.
1,580 messages written by language models and checked by its author. It is SYNTHETIC, so it cannot
show real-world accuracy. It is useful for one thing: its "safe" half imitates genuine bank, courier
and bill messages, which real public datasets hardly contain, so it is a fair false-alarm test written
by somebody else. Never used for training or for choosing thresholds.
"""
from __future__ import annotations

import csv
import urllib.request

from .schema import RAW_DIR, Record, dedup_key, validate

NAME = "indic_ai_written"
REVISION = "45e92c38ba20e973ef3ff5d1893a0a710f622018"
HOME = "https://huggingface.co/datasets/Ridham115/indian-scam-sms-synthetic-audited"
RAW_FILE = RAW_DIR / "indic_ai_written.csv"

INFO = {
    "name": NAME, "version": f"HF revision {REVISION[:12]}", "kind": "synthetic", "source_url": HOME,
    "licence": "CC BY 4.0",
    "description": "AI-written Indian scam messages and genuine look-alikes from another author. Evaluation only.",
    "labels": "label_binary only (scam=1, safe=0); category is null",
    "split": "all rows test (evaluation only)",
}


def download(timeout: int = 120) -> None:
    if not RAW_FILE.exists():
        RAW_FILE.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(f"{HOME}/resolve/{REVISION}/data/synthetic_audited.csv",
                                     headers={"User-Agent": "scamshield-data/2.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            RAW_FILE.write_bytes(resp.read())


def build() -> list[Record]:
    download()
    rows, seen = [], set()
    with RAW_FILE.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            key = dedup_key(r["text"])
            if r["label"] not in ("safe", "scam") or key in seen:
                continue
            seen.add(key)
            rows.append(Record(text=r["text"].strip(), label_binary=int(r["label"] == "scam"), category=None,
                               source=NAME, split="test", group=f"indic:{r['row_id']}"))
    validate(rows)
    return rows
