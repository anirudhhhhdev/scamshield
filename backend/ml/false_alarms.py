"""What does the "own place" rule (app/services/own_place.py) change? The same messages, with and without it.

    python -m ml.false_alarms                                   # hand-written messages and real scam SMS
    python -m ml.false_alarms --sets ushaar_ai_written --model-version lodo_base --model-dir <dir>

The test sets are scored with `python -m ml.system_eval --split test`. Results: experiments/results/false-alarms-*/.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path

from .data import registry
from .system_eval import BACKEND, RESULTS, score, table

HANDWRITTEN = BACKEND / "tests" / "data" / "false_alarm_messages.jsonl"


def handwritten() -> list[dict]:
    rows = [json.loads(line) for line in HANDWRITTEN.read_text(encoding="utf-8").splitlines() if line]
    return [{"text": r["text"], "label_binary": int(r["label"] == "scam")} for r in rows]


def main() -> None:
    from app.services import analyzer
    from app.services.classifier import ScamModel, artifact_paths

    ap = argparse.ArgumentParser()
    ap.add_argument("--model-version", default="2.3.0")
    ap.add_argument("--model-dir", type=Path, default=BACKEND / "models")
    ap.add_argument("--sets", nargs="*", default=["reported_sms"])
    args = ap.parse_args()
    model = ScamModel(*artifact_paths(args.model_version, args.model_dir))
    data = {"false_alarm_messages": ("hand-written", handwritten())}
    for s in args.sets:
        data[s] = (registry.info(s)["kind"], [r for r in registry.load(s) if r["split"] in ("train", "val")])
    rule, res = analyzer.only_own_place, {}
    for name, fn in (("before", lambda *_: False), ("after", rule)):
        analyzer.only_own_place = fn
        res[name] = {s: {"kind": kind, **score(rows, model)} for s, (kind, rows) in data.items()}
    analyzer.only_own_place = rule
    out = RESULTS / f"false-alarms-v{args.model_version}-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    out.mkdir(parents=True)
    (out / "false_alarms.json").write_text(json.dumps(res, indent=2) + "\n")
    lines = [f"# The \"own place\" rule, model {args.model_version}", "",
             "false_alarm_messages: 40 messages written by hand for this project, not real. Other sets: training and validation parts.",
             "", "## Without the rule", "", *table(res["before"]), "", "## With the rule", "", *table(res["after"])]
    (out / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
