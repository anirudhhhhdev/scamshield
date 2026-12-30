"""Data quality report: size, class balance, missing text, duplicates, and overlap between training and test data.

    python -m ml.data.audit        # writes experiments/results/data-audit-<time>/
"""
from __future__ import annotations

import json
from collections import Counter
from datetime import datetime
from pathlib import Path

from . import registry
from .reported import letters_key

RESULTS = Path(__file__).resolve().parents[3] / "experiments" / "results"
NAMES = ["reported_sms", "reported_email", "uci_sms_spam", "synthetic_in", "ushaar_ai_written", "indic_ai_written",
         "all_scam_spam_short"]


def audit(names=NAMES) -> dict:
    data = {n: registry.load(n) for n in names}
    # letters only, so the same message with other numbers or spacing also counts as a repeat
    train_keys = {letters_key(r["text"]) for rows in data.values() for r in rows if r["split"] == "train"}
    out = {}
    for name, rows in data.items():
        keys = [letters_key(r["text"]) for r in rows]
        lengths = sorted(len(r["text"]) for r in rows)
        out[name] = {
            "kind": registry.info(name)["kind"], "rows": len(rows),
            "scam": sum(r["label_binary"] for r in rows), "normal": sum(1 - r["label_binary"] for r in rows),
            "splits": dict(Counter(r["split"] for r in rows)),
            "missing_text": sum(not r["text"].strip() for r in rows),
            "missing_label": sum(r["label_binary"] not in (0, 1) for r in rows),
            "exact_duplicates": len(rows) - len({r["text"] for r in rows}),
            "same_letters": len(rows) - len(set(keys)),
            "test_rows_also_in_training": sum(r["split"] == "test" and k in train_keys for r, k in zip(rows, keys, strict=True)),
            "median_length": lengths[len(lengths) // 2], "longest": lengths[-1],
        }
    return out


def without_overlap(version: str) -> dict:
    """Do the look-alike rows flatter the test scores? Whole-system results with and without them."""
    from app.services.classifier import ScamModel, artifact_paths
    from ml.system_eval import score
    model = ScamModel(*artifact_paths(version, Path(__file__).resolve().parents[2] / "models"))
    train_keys = {letters_key(r["text"]) for n in NAMES for r in registry.load(n) if r["split"] == "train"}
    out = {}
    for name in ("uci_sms_spam", "indic_ai_written", "all_scam_spam_short"):
        rows = [r for r in registry.load(name) if r["split"] == "test"]
        out[name] = {"all": score(rows, model), "without_overlap": score([r for r in rows if letters_key(r["text"]) not in train_keys], model)}
    return out


def main() -> None:
    version = "2.3.0"
    res = audit()
    out = RESULTS / f"data-audit-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    out.mkdir(parents=True)
    effect = without_overlap(version)
    (out / "audit.json").write_text(json.dumps({"datasets": res, "overlap_effect": effect}, indent=2) + "\n")
    cols = ["kind", "rows", "scam", "normal", "missing_text", "missing_label", "exact_duplicates", "same_letters",
            "test_rows_also_in_training", "median_length", "longest"]
    lines = ["# Data audit", "", "| dataset | " + " | ".join(c.replace("_", " ") for c in cols) + " |",
             "|---" * (len(cols) + 1) + "|"]
    lines += [f"| {n} | " + " | ".join(str(d[c]) for c in cols) + " |" for n, d in res.items()]
    lines += ["", f"## Effect of the test rows that also occur in training (whole system, v{version})", "",
              "| dataset | data | flagged, all rows | flagged, without them |", "|---|---|---|---|"]
    for n, d in effect.items():
        lines += [f"| {n} | {k} | {d['all'][k]['flagged_rate']:.1%} of {d['all'][k]['n']} | "
                  f"{d['without_overlap'][k]['flagged_rate']:.1%} of {d['without_overlap'][k]['n']} |" for k in ("scam", "normal")]
    (out / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
