"""Evidence for the shipped model: 5-fold cross-validation, classification reports and figures.

    python -m ml.report                 # about a minute; needs requirements-ml.txt for the figures

Cross-validation retrains the same recipe 5 times on TRAIN only, with whole groups (same template or
scenario) kept in one fold, and scores the fold that was left out. It shows how much the result depends
on luck. The figures and reports score the shipped file on the TEST splits. Nothing is chosen here.
Writes experiments/results/report-v<version>-<time>/.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path

import numpy as np
from joblib import Parallel, delayed
from sklearn.metrics import average_precision_score, classification_report, confusion_matrix, roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold

from .experiment import fit_model, row_weights, select
from .features import fit_features
from .models import make_model

BACKEND = Path(__file__).resolve().parents[1]
RESULTS = BACKEND.parent / "experiments" / "results"
CONFIG = BACKEND.parent / "experiments" / "configs" / "reported-plus-indic.json"
FIGURE_SETS = ["reported_sms_test", "reported_email_test", "uci_test"]


def one_fold(cfg: dict, train, held_out) -> dict[str, dict]:
    feats, X = fit_features([r["text"] for r in train], cfg.get("features"))
    y = np.array([r["label_binary"] for r in train])
    groups = np.array([r["group"] for r in train])
    model = fit_model(make_model(cfg["main_model"], cfg["seed"], cfg["model_params"]), X, y, groups, row_weights(train))
    out = {}
    for name in sorted({r["source"] for r in held_out}):
        rows = [r for r in held_out if r["source"] == name]
        yt = np.array([r["label_binary"] for r in rows])
        p = model.predict_proba(feats.transform([r["text"] for r in rows]))[:, 1]
        hit = p >= 0.5
        tp = int((hit & (yt == 1)).sum())
        prec, rec = tp / max(1, int(hit.sum())), tp / max(1, int(yt.sum()))
        out[name] = {"recall": rec, "precision": prec, "f1": 2 * prec * rec / max(1e-9, prec + rec),
                     "false_alarm_rate": float(hit[yt == 0].mean()), "roc_auc": float(roc_auc_score(yt, p)),
                     "pr_auc": float(average_precision_score(yt, p))}
    return out


def cross_validate(cfg: dict, folds: int = 5) -> dict:
    rows = select(cfg["train"])
    strata = [f"{r['source']}{r['label_binary']}" for r in rows]
    cv = StratifiedGroupKFold(folds, shuffle=True, random_state=cfg["seed"])
    parts = Parallel(n_jobs=3)(delayed(one_fold)(cfg, [rows[i] for i in tr], [rows[i] for i in te])
                               for tr, te in cv.split(rows, strata, [r["group"] for r in rows]))
    return {name: {m: {"mean": round(float(np.mean([p[name][m] for p in parts])), 4),
                       "std": round(float(np.std([p[name][m] for p in parts])), 4)} for m in parts[0][name]}
            for name in parts[0]}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model-version", default="2.3.0")
    ap.add_argument("--config", type=Path, default=CONFIG)
    args = ap.parse_args()
    from app.services.classifier import ScamModel, artifact_paths

    from . import plots
    cfg = json.loads(args.config.read_text())
    model = ScamModel(*artifact_paths(args.model_version, BACKEND / "models"))
    out = RESULTS / f"report-v{args.model_version}-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    (out / "figures").mkdir(parents=True)
    threshold = model.ops["model_threshold"]
    result = {"model_version": args.model_version, "threshold": threshold, "cross_validation": cross_validate(cfg), "test": {}}
    lines = [f"# Evidence for model {args.model_version} (classifier only, no rules)", "",
             "## 5-fold cross-validation on the training data (cut-off 0.5, mean ± standard deviation)", "",
             "| dataset | recall | precision | F1 | false alarms | ROC-AUC |", "|---|---|---|---|---|---|"]
    for name, m in result["cross_validation"].items():
        lines.append(f"| {name} | " + " | ".join(f"{m[k]['mean']:.3f} ± {m[k]['std']:.3f}" for k in
                                                 ("recall", "precision", "f1", "false_alarm_rate", "roc_auc")) + " |")
    lines += ["", f"## Test splits (cut-off {threshold:.3f}, chosen on validation)"]
    for name in FIGURE_SETS:
        rows = select(cfg["test_sets"][name])
        y = np.array([r["label_binary"] for r in rows])
        p = model.binary.predict_proba(model.features.transform([r["text"] for r in rows]))[:, 1]
        pred = (p >= threshold).astype(int)
        cm = confusion_matrix(y, pred).tolist()
        result["test"][name] = {"confusion_matrix": cm, "report": classification_report(
            y, pred, target_names=["normal", "scam"], output_dict=True, zero_division=0)}
        plots.roc_pr(y, {f"v{args.model_version}": p}, f"{name}: ROC and precision-recall", out / "figures" / f"{name}_roc_pr.png")
        plots.confusion(cm, f"{name}: confusion matrix", out / "figures" / f"{name}_confusion.png")
        plots.reliability(y, {f"v{args.model_version}": p}, f"{name}: calibration", out / "figures" / f"{name}_calibration.png")
        lines += ["", f"### {name}", "", "```",
                  classification_report(y, pred, target_names=["normal", "scam"], digits=3, zero_division=0).rstrip(), "```", "",
                  f"Confusion matrix (rows: truth normal, scam; columns: predicted normal, scam): {cm}"]
    (out / "report.json").write_text(json.dumps(result, indent=2) + "\n")
    (out / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
