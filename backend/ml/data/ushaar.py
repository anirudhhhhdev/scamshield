"""Third-party, AI-WRITTEN Indian SMS in English and romanised Hindi / Tamil (SYNTHETIC, binary labels).

https://huggingface.co/datasets/Kalv/ushaar-sms-scam (pinned revision) - CC BY 4.0.

Why it is here: public data has thousands of real scams that mention Indian banks but almost no genuine
bank, tax, courier or bill messages. A model trained on that learns "bank words = scam" (measured: see
experiments/results/system-test-v2.2.0-*). More than half of this set imitates genuine messages.
It is synthetic, so scores on it say nothing about real-world accuracy.

What we keep: scam and safe rows in Latin script ("suspicious" rows are dropped: no clear label).
Placeholders such as [PHONE] are removed, like the tags in ml/data/reported.py.
    train.jsonl -> train, dev.jsonl -> val, challenge_v2.jsonl (hard cases, other writer models) -> test
"""
from __future__ import annotations

import json
import re
import urllib.request

from ..preprocess import letter_stats
from .schema import RAW_DIR, Record, dedup_key, validate

NAME = "ushaar_ai_written"
REVISION = "69cffd3057e2984bc1586c45a4d25852ef8420c9"
HOME = "https://huggingface.co/datasets/Kalv/ushaar-sms-scam"
FILES = {"test": "challenge_v2.jsonl", "val": "dev.jsonl", "train": "train.jsonl"}
MSG_RE = re.compile(r"<msg>(.*?)</msg>", re.S)
PLACEHOLDER_RE = re.compile(r"\[[A-Z_]{3,12}\]")
MAX_NON_LATIN = 0.30  # the app answers "uncertain" above this share anyway

INFO = {
    "name": NAME, "version": f"HF revision {REVISION[:12]}", "kind": "synthetic", "source_url": HOME,
    "licence": "CC BY 4.0",
    "description": "AI-written Indian scam messages and genuine look-alikes (English, Hinglish, Tanglish) by another author.",
    "labels": "label_binary only (scam=1, safe=0); category is null",
    "split": "the source's own scenario-grouped split; test = its separate hard set",
}


def download(timeout: int = 120) -> None:
    for name in FILES.values():
        path = RAW_DIR / "ushaar" / name
        if path.exists():
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(f"{HOME}/resolve/{REVISION}/{name}", headers={"User-Agent": "scamshield-data/2.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            path.write_bytes(resp.read())


def parse(line: dict) -> tuple[str, int] | None:
    """(message text, label), or None when the row is not used."""
    m = MSG_RE.search(line["prompt"])
    if not m or line["verdict"] not in ("safe", "scam"):
        return None
    text = re.sub(r"\s+", " ", PLACEHOLDER_RE.sub(" ", m.group(1)))
    text = re.sub(r"\s+([.,;:!?)])", r"\1", text).strip()
    letters, latin = letter_stats(text)
    if letters < 8 or 1 - latin / letters > MAX_NON_LATIN:
        return None
    return text, int(line["verdict"] == "scam")


def build() -> list[Record]:
    download()
    rows, seen = [], set()
    for split, name in FILES.items():
        for raw in (RAW_DIR / "ushaar" / name).read_text(encoding="utf-8").splitlines():
            line = json.loads(raw)
            got = parse(line)
            if got is None or dedup_key(got[0]) in seen:
                continue
            seen.add(dedup_key(got[0]))
            rows.append(Record(text=got[0], label_binary=got[1], category=None, source=NAME, split=split,
                               group=f"ushaar:{line['group']}"))
    validate(rows)
    return rows
