"""Real scam messages that people reported in public, plus real normal messages (binary labels).

https://huggingface.co/datasets/rasheq/scam-shield-sms (pinned revision below). The publisher declares
CC BY 4.0 and names these upstream sources, which must be credited:
  - Agarwal, Papasavva, Suarez-Tangil, Vasek (2025), Fishing for Smishing, ACM IMC, doi:10.1145/3730567.3764431
  - Mishra, Soni (2022), SMS Phishing Dataset, Mendeley Data, doi:10.17632/f45bkkt8pr.1
  - Nahapetyan et al. (2024), On SMS Phishing Tactics and Infrastructure, IEEE S&P
  - Nazario phishing corpus; Metsis et al. (2006), Enron-Spam (e-mail rows only)
We rely on the publisher's licence statement; the upstream licences were not re-checked one by one. The
messages are downloaded at build time and never committed.

What we keep, and why:
  - only rows with origin "real" (the source also has AI-written and translated rows: NOT used),
  - only "scam" (1) and "safe" (0). Its third label, "spam" (adverts), is dropped: an advert is
    neither a scam nor a safe message, so forcing it into either class would teach a wrong lesson,
  - nothing that already exists in the UCI collection (one upstream source reuses UCI messages),
  - the source's own split, which keeps messages with the same template together.

LEAK GUARD: the source hides links, numbers and addresses behind tags such as <URL>, much more often
in scams than in normal messages. A model would learn "<URL> = scam", which no real message contains.
Every tag is removed, so the model has to judge the wording.
"""
from __future__ import annotations

import csv
import re
import sys
import urllib.request

from .schema import RAW_DIR, Record, validate

REVISION = "596ea9aab799041e8629e77b22e43909c008bc36"
URL = "https://huggingface.co/datasets/rasheq/scam-shield-sms"
FILES = {"train": "train.csv", "val": "val.csv", "test": "test.csv"}
MAX_CHARS = 2000  # the app's own limit
TAG_RE = re.compile(r"<(?:URL|NUMBER|PHONE_NUMBER|EMAIL_ADDRESS)>|\[email\s*protected\]|\[URL\]", re.I)
SPACE_BEFORE_PUNCT = re.compile(r"\s+([.,;:!?)\]])")
_NOT_LETTERS = re.compile(r"[^a-z]+")


def raw_file(split: str):
    return RAW_DIR / "reported" / FILES[split]


def letters_key(text: str) -> str:
    """Letters only: matches the same message even when its numbers were masked differently."""
    return _NOT_LETTERS.sub("", TAG_RE.sub("", text).lower())


def clean(text: str) -> str:
    text = re.sub(r"\s+", " ", TAG_RE.sub(" ", text))
    return SPACE_BEFORE_PUNCT.sub(r"\1", text).strip()[:MAX_CHARS]


def download(timeout: int = 180) -> None:
    for split, name in FILES.items():
        path = raw_file(split)
        if path.exists():
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(f"{URL}/resolve/{REVISION}/{name}", headers={"User-Agent": "scamshield-data/2.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            path.write_bytes(resp.read())


def rows_from(raw: list[tuple[str, dict]], channel: str, source: str, exclude: set[str]) -> list[Record]:
    """(split, csv row) pairs -> records. Test and validation are read first, so a message that
    appears twice is kept for evaluation and removed from training."""
    out: list[Record] = []
    seen: set[str] = set()
    order = {"test": 0, "val": 1, "train": 2}
    for i, (split, r) in enumerate(sorted(raw, key=lambda x: order[x[0]])):
        if r["origin"] != "real" or r["channel"] != channel or r["label"] not in ("safe", "scam"):
            continue
        text, key = clean(r["text"]), letters_key(r["text"])
        if len(key) < 8 or key in seen or key in exclude:
            continue
        seen.add(key)
        out.append(Record(text=text, label_binary=int(r["label"] == "scam"), category=None, source=source,
                          split=split, group=f"{source}:{i}"))
    validate(out)
    return out


def read_raw() -> list[tuple[str, dict]]:
    download()
    csv.field_size_limit(min(sys.maxsize, 2**31 - 1))
    raw = []
    for split in FILES:
        with raw_file(split).open(encoding="utf-8", newline="") as f:
            raw += [(split, r) for r in csv.DictReader(f)]
    return raw


def _info(name: str, description: str) -> dict:
    return {
        "name": name, "version": f"HF revision {REVISION[:12]}", "kind": "real", "source_url": URL,
        "licence": "CC BY 4.0 (as declared by the publisher; it credits several upstream sources)",
        "citation": "rasheq/scam-shield-sms; Agarwal et al. (2025) IMC; Mishra & Soni (2022) Mendeley Data; "
                    "Nahapetyan et al. (2024) IEEE S&P; Nazario phishing corpus; Metsis et al. (2006) Enron-Spam",
        "description": description,
        "labels": "label_binary only (scam=1, safe=0); adverts dropped; category is null",
        "split": "the source's own template-grouped split, minus anything already in uci_sms_spam",
    }


class ReportedSMS:
    NAME = "reported_sms"
    INFO = _info(NAME, "Real SMS: scams reported by the public worldwide (many naming Indian banks) and normal messages. "
                       "Links and numbers were hidden by the source and are removed here. Some labels are noisy.")

    @staticmethod
    def build(exclude: set[str] | None = None) -> list[Record]:
        return rows_from(read_raw(), "sms", ReportedSMS.NAME, exclude or set())


class ReportedEmail:
    NAME = "reported_email"
    INFO = _info(NAME, "Real e-mails: phishing (2015-2025) and Enron office mail (2000-2002). The two classes come from "
                       "different decades and sources, so scores on it are optimistic.")

    @staticmethod
    def build(exclude: set[str] | None = None) -> list[Record]:
        return rows_from(read_raw(), "email", ReportedEmail.NAME, exclude or set())
