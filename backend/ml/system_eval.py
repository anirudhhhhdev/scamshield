"""Score the WHOLE system (model + rules + "can't tell") on real and synthetic sets, exactly as the API does.

    python -m ml.system_eval --model-version 2.1.0 --split val          # while developing
    python -m ml.system_eval --model-version 2.1.0 --split test         # final numbers only

The other scripts score the classifier. This one calls `analyze`, the function behind the website, so
it answers the question a user cares about: of 100 scams, how many are flagged, how many get "we can't
tell", and how many are wrongly called safe? Results go to experiments/results/system-<split>-v<version>-<time>/.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import datetime
from math import sqrt
from pathlib import Path

from .data import registry

BACKEND = Path(__file__).resolve().parents[1]
RESULTS = BACKEND.parent / "experiments" / "results"
SETS = ["reported_sms", "reported_email", "uci_sms_spam", "synthetic_in", "ushaar_ai_written", "indic_ai_written"]


def wilson(k: int, n: int, z: float = 1.96) -> list[float]:
    """95% range for a share measured on n messages. Small sets give wide ranges."""
    p, d = k / n, 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / d, z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(max(0.0, mid - half), 4), round(min(1.0, mid + half), 4)]


def score(rows, model) -> dict:
    from app.services.analyzer import analyze

    out = {}
    for label, name in ((1, "scam"), (0, "normal")):
        c: Counter = Counter()
        for r in rows:
            if r["label_binary"] == label:
                a = analyze(r["text"][:2000], None, {}, model)
                c["cant_tell" if a["status"] != "decided" else a["verdict"]] += 1
        n = sum(c.values())
        if n:
            flagged = c["Scam"] + c["Suspicious"]
            out[name] = {"n": n, "flagged": flagged, "cant_tell": c["cant_tell"], "called_safe": c["Safe"],
                         "suspicious": c["Suspicious"], "scam": c["Scam"],
                         "flagged_rate": round(flagged / n, 4), "cant_tell_rate": round(c["cant_tell"] / n, 4),
                         "called_safe_rate": round(c["Safe"] / n, 4),
                         "flagged_ci95": wilson(flagged, n), "called_safe_ci95": wilson(c["Safe"], n)}
    return out


def evaluate(model, split: str, names=SETS) -> dict:
    res = {}
    for name in names:
        rows = [r for r in registry.load(name) if r["split"] == split]
        if rows:
            res[name] = {"kind": registry.info(name)["kind"], **score(rows, model)}
    return res


def table(res: dict) -> list[str]:
    lines = ["| set | data | messages | flagged | 95% range | can't tell | called safe |", "|---|---|---|---|---|---|---|"]
    for name, d in res.items():
        for label in ("scam", "normal"):
            if label in d:
                x = d[label]
                lines.append(f"| {name} | {d['kind']} {label} | {x['n']} | {x['flagged']} ({x['flagged_rate']:.1%}) | "
                             f"{x['flagged_ci95'][0]:.1%} - {x['flagged_ci95'][1]:.1%} | "
                             f"{x['cant_tell']} ({x['cant_tell_rate']:.1%}) | {x['called_safe']} ({x['called_safe_rate']:.1%}) |")
    return lines


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model-version", default="2.3.0")
    ap.add_argument("--model-dir", type=Path, default=BACKEND / "models")
    ap.add_argument("--results-dir", type=Path, default=RESULTS)
    ap.add_argument("--split", choices=["val", "test"], default="val")
    ap.add_argument("--save", action="store_true", help="write the test results into the model card")
    args = ap.parse_args()
    if args.save and args.split != "test":
        ap.error("--save needs --split test")
    from app.services.classifier import ScamModel, artifact_paths
    model = ScamModel(*artifact_paths(args.model_version, args.model_dir))
    res = evaluate(model, args.split)
    out = args.results_dir / f"system-{args.split}-v{args.model_version}-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    out.mkdir(parents=True, exist_ok=True)
    (out / "system.json").write_text(json.dumps({"model_version": args.model_version, "split": args.split, "sets": res}, indent=2) + "\n")
    lines = [f"# Whole system, model {args.model_version}, {args.split} split", "",
             "For scams, 'flagged' should be high. For normal messages it should be low.", "", *table(res)]
    (out / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"wrote {out}")
    if args.save:
        card_path = artifact_paths(args.model_version, args.model_dir)[1]
        card = json.loads(card_path.read_text())
        card["metrics"]["whole_system_test"] = {"run": out.name, "sets": res}
        card_path.write_text(json.dumps(card, indent=2) + "\n")
        print(f"saved whole-system results into {card_path.name}")


if __name__ == "__main__":
    main()
