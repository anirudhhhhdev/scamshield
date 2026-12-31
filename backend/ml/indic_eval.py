"""Score the whole system on messages in Indian scripts (Hindi, Bengali, Telugu, Tamil ...).

    python -m ml.indic_eval --part practice             # while writing the word lists
    python -m ml.indic_eval --part test --label after   # final numbers only

Three sources, none of them a sample of real Indian messages, so these numbers do not show real-world accuracy:
    hindi       AI-written by another author (indic_ai_written, rows mostly in Devanagari)
    bengali     real and written SMS from Bangladesh (bengali_sms)
    translated  AI-written English messages, machine-translated into nine languages (data/translated/)
Results go to experiments/results/indic-<part>-<label>-<time>/.
"""
from __future__ import annotations

import argparse
import csv
import json
from datetime import datetime
from pathlib import Path

from .data import registry
from .preprocess import quality_signals
from .system_eval import score, table

BACKEND = Path(__file__).resolve().parents[1]
RESULTS = BACKEND.parent / "experiments" / "results"
TRANSLATED = BACKEND / "data" / "translated"


def native(text: str) -> bool:
    return quality_signals(text)["non_latin_ratio"] > 0.30


def sets(part: str) -> dict[str, tuple[str, list[dict]]]:
    out = {}
    if part == "test":
        out["hindi"] = ("AI-written", [r for r in registry.load("indic_ai_written") if native(r["text"])])
    bengali = [r for r in registry.load("bengali_sms") if (r["split"] == "test") == (part == "test")]
    ads = [r for r in bengali if r["group"].startswith("promo")]
    out["bengali"] = ("real and written", [r for r in bengali if r not in ads])
    out["bengali adverts"] = ("real and written", ads)
    with (TRANSLATED / f"{part}.csv").open(encoding="utf-8", newline="") as f:
        rows = [{**r, "label_binary": int(r["label"] == "scam")} for r in csv.DictReader(f)]
    out["translated, all 9"] = ("machine-translated", rows)
    for lang in dict.fromkeys(r["language"] for r in rows):
        out[f"translated {lang}"] = ("machine-translated", [r for r in rows if r["language"] == lang])
    return out


def main() -> None:
    from app.services.classifier import get_model

    ap = argparse.ArgumentParser()
    ap.add_argument("--part", choices=["practice", "test"], default="practice")
    ap.add_argument("--label", default="run", help="name for this run, for example before or after")
    args = ap.parse_args()
    model = get_model()
    res = {name: {"kind": kind, **score(rows, model)} for name, (kind, rows) in sets(args.part).items()}
    out = RESULTS / f"indic-{args.part}-{args.label}-{datetime.now():%Y%m%d-%H%M%S}"
    out.mkdir(parents=True)
    (out / "metrics.json").write_text(json.dumps({"part": args.part, "label": args.label, "sets": res}, indent=2) + "\n")
    lines = [f"# Messages in Indian scripts, {args.part} part, {args.label}", "",
             "Not real Indian messages: see ml/indic_eval.py for what each set is. \"Can't tell\" is the Uncertain answer.", "",
             *table(res)]
    (out / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines), f"\nsaved to {out}")


if __name__ == "__main__":
    main()
