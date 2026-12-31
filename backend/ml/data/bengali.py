"""Bengali SMS from Bangladesh: real and written scam, advertising and normal messages.

https://huggingface.co/datasets/shariul-islam/bengali-sms-smishing-dataset (pinned revision) - MIT.
7,005 messages with the labels smish / promo / normal. Its author collected some and wrote some, so it is
not purely real data, and scams in Bangladesh differ from those in India (bKash instead of UPI).

Used only for the Indian-script word lists (app/services/indic.py): train + validation while writing the
lists, the source's own test split only for the final measurement. The classifier never sees it.
We keep the rows written mostly in Bengali letters. The messages are not committed to this repository.
"""
from __future__ import annotations

import urllib.request

from ..preprocess import quality_signals
from .schema import RAW_DIR, Record, dedup_key, validate

NAME = "bengali_sms"
REVISION = "9d7c131cc63187c54dfd069d8070776c82f0be45"
HOME = "https://huggingface.co/datasets/shariul-islam/bengali-sms-smishing-dataset"
SPLIT_FILES = {"test": "test", "val": "validation", "train": "train"}
MIN_BENGALI = 0.30

INFO = {
    "name": NAME, "version": f"HF revision {REVISION[:12]}", "kind": "real and written", "source_url": HOME,
    "licence": "MIT",
    "description": "Bengali-script SMS from Bangladesh. Used for the Indian-script word lists only, never for the model.",
    "labels": "label_binary: smish = 1, promo and normal = 0; category is null; the group starts with the source label",
    "split": "the source's own split",
}


def download(timeout: int = 120) -> None:
    for name in SPLIT_FILES.values():
        path = RAW_DIR / "bengali" / f"{name}.parquet"
        if path.exists():
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(f"{HOME}/resolve/{REVISION}/data/{name}-00000-of-00001.parquet",
                                     headers={"User-Agent": "scamshield-data/2.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            path.write_bytes(resp.read())


def build() -> list[Record]:
    import pyarrow.parquet as pq  # only needed to rebuild this file (requirements-ml.txt)

    download()
    rows, seen = [], set()
    for split, name in SPLIT_FILES.items():
        for i, r in enumerate(pq.read_table(RAW_DIR / "bengali" / f"{name}.parquet").to_pylist()):
            text = " ".join(r["text"].split())
            key = dedup_key(text)
            if key in seen or quality_signals(text)["non_latin_ratio"] <= MIN_BENGALI:
                continue
            seen.add(key)
            rows.append(Record(text=text, label_binary=int(r["label"] == "smish"), category=None, source=NAME,
                               split=split, group=f"{r['label']}:{split}:{i}"))
    validate(rows)
    return rows
