"""Train the production model and write a versioned artifact + model card.

    python -m ml.train                                       # version 2.3.0 (config reported-plus-indic)
    python -m ml.fusion --model-version 2.3.0 --save         # then: combiner weights and cut-offs
    python -m ml.system_eval --model-version 2.3.0 --split test --save   # then: whole-system results

What it does (see ml/experiment.py for the details):
  1. builds / loads the datasets listed in the config,
  2. fits TF-IDF features + calibrated logistic regression + the category head on TRAIN,
  3. evaluates every baseline on VAL / TEST,
  4. records the run in experiments/results/<run_id>/ (metrics, config, env, errors),
  5. saves models/scamshield-<version>.joblib and models/scamshield-<version>.card.json.

The shipped model is the one trained on the TRAIN split only - it is exactly the model whose
test metrics are reported (no refit on validation or test data).
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import joblib

from .experiment import REPO_ROOT, env_info, run_experiment, write_run
from .templates import ALL_CATEGORIES, CATEGORY_LABELS

BACKEND = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG = REPO_ROOT / "experiments" / "configs" / "reported-plus-indic.json"
DEFAULT_VERSION = "2.3.0"

LIMITATIONS = [
    "No automatic check is complete: some real scams are still called safe, and some genuine messages are flagged.",
    "Real normal messages from Indian banks, couriers and shops are rare in public data, so false alarms on them "
    "are measured mostly on synthetic messages.",
    "On AI-written Indian messages by a different author the system is clearly weaker than on its own test data "
    "(see indic_ai_written and ushaar_test in the results).",
    "The 14-way scam type is learned ONLY from synthetic, template-generated Indian messages and was never "
    "checked on real ones.",
    "The reported scams come from public complaints. The data's publisher warns that some labels are wrong, and it "
    "hid links and numbers, so link checks cannot help on that test set.",
    "E-mail scores are optimistic: the phishing mails are from 2015-2025 and the normal ones from 2000-2002.",
    "The model reads English and Hindi written in English letters. It is not used for messages in Hindi, Telugu and "
    "other Indian scripts: hand-made word lists look for scam signs there, and never call such a message safe.",
    "The scam probability assumes that scams and normal messages are equally common. In daily life scams are rarer, so "
    "it is a risk score for comparing messages, not the real chance of fraud.",
    "Scam scripts change quickly; the model only knows wording it has seen.",
]


def headline(res: dict, main: str) -> dict:
    out = {}
    for k, t in res["models"][main]["test"].items():
        m = t["at_tuned"]
        out[k] = {x: m[x] for x in ("n", "precision", "recall", "f1", "roc_auc", "pr_auc", "brier", "ece")}
    return out


def build_card(cfg: dict, res: dict, version: str, run_id: str) -> dict:
    main = cfg["main_model"]
    env = env_info()
    weighting = ("scam and normal rows weighted equally inside each dataset" if cfg.get("row_weighting") == "per_source"
                 else "class_weight=balanced")
    baselines = {name: {k: {x: t["at_tuned"][x] for x in ("precision", "recall", "f1", "pr_auc")}
                        for k, t in m["test"].items()} for name, m in res["models"].items()}
    calib = {}
    for name in ("logreg_uncal", "logreg_cal"):
        if name in res["models"]:
            calib[name] = {k: {"brier": t["at_default"]["brier"], "ece": t["at_default"]["ece"]}
                           for k, t in res["models"][name]["test"].items()}
            calib[name]["val"] = {"brier": res["models"][name]["val"]["brier"], "ece": res["models"][name]["val"]["ece"]}
    used: dict[str, set[str]] = {}
    for part in ("train", "val"):
        for spec in cfg[part]:
            used.setdefault(spec["dataset"], set()).add(part)
    for specs in cfg["test_sets"].values():
        for spec in specs:
            used.setdefault(spec["dataset"], set()).add("test")
    datasets = []
    for name, info in res["data"].items():
        d = {k: info.get(k) for k in ("name", "kind", "version", "source_url", "licence",
                                      "processed_sha256", "raw_sha256", "counts", "description")}
        d["used_for"] = [p for p in ("train", "val", "test") if p in used.get(name, set())]
        datasets.append(d)
    return {
        "model_name": "scamshield-text",
        "model_version": version,
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "experiment_run": run_id,
        "git_commit": env["git_commit"],
        "intended_use": "Assist a person in judging whether an SMS / WhatsApp message is a scam. "
                        "Advisory only - not a guarantee, not for automated blocking.",
        "pipeline": [f"normalise text (lower-case, numbers -> {'length buckets' if (cfg.get('features') or {}).get('number_mode') == 'buckets' else '0'}, length preserving)",
                     "TF-IDF word 1-2-grams + char_wb 3-5-grams",
                     f"{main}: LogisticRegression ({weighting}) + sigmoid calibration, GroupKFold(3)",
                     "multinomial LogisticRegression category head (synthetic labels)",
                     "learned combiner of model and red-flag rules, then community reports (ml.fusion)",
                     "cut-offs and the \"we can't tell\" zone chosen on validation"],
        "training_data": {
            "datasets": datasets,
            "train_rows": res["sizes"]["train"],
            "val_rows": res["sizes"]["val"],
            "contains_synthetic": any(d["kind"] == "synthetic" for d in datasets),
            "note": "synthetic_in (templates) and ushaar_ai_written (AI-written) are SYNTHETIC. uci_sms_spam, reported_sms and reported_email are REAL.",
        },
        "preprocessing_version": env["preprocess_version"],
        "hyperparameters": {"features": cfg.get("features"), "model": cfg.get("model_params"), "seed": cfg.get("seed")},
        "libraries": env["libraries"],
        "python": env["python"],
        "operating_points": res["system"]["operating_points"],
        "metrics": {
            "main_model_test": headline(res, main),
            "full_system_test": {k: {a: {x: v[a][x] for x in ("precision", "recall", "f1")}
                                     for a in ("flag_if_suspicious_or_scam", "flag_if_scam")} |
                                 {"verdict_counts": v["verdict_counts"], "abstention": v["abstention_uncertain_band"]}
                                 for k, v in res["system"]["test"].items()},
            "category_head_test": {k: {"accuracy": c["accuracy"], "macro_f1": c["macro_f1"], "n": c["n"]}
                                   for k, c in res.get("category", {}).items()},
            "baselines_test_at_val_threshold": baselines,
            "calibration": calib,
        },
        "test_set_notes": {
            "synthetic_test": "SYNTHETIC - held-out templates, never seen in training",
            "uci_test": "REAL - UCI SMS Spam Collection, stratified 15% test split",
            "reported_sms_test": "REAL - scam SMS reported by the public, plus normal SMS",
            "reported_email_test": "REAL - phishing e-mails and old office e-mails; easier than real life",
            "indic_ai_written": "SYNTHETIC - Indian messages written by AI models, from another author; never used in training. Version 2.2.0's result on it "
                                "led to adding ushaar_ai_written in 2.3.0, so it is no longer a blind test",
            "ushaar_test": "SYNTHETIC - separate hard set of the AI-written Indian messages used in training",
            "all_scam_spam_short": "REAL - multilingual email/message spam, out-of-domain stress test",
        },
        "categories": {c: CATEGORY_LABELS[c] for c in ALL_CATEGORIES},
        "limitations": LIMITATIONS,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    ap.add_argument("--version", default=DEFAULT_VERSION)
    ap.add_argument("--model-dir", type=Path, default=BACKEND / "models")
    args = ap.parse_args()
    cfg = json.loads(args.config.read_text())
    run_id = f"{cfg['name']}-train-v{args.version}-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}"
    out = REPO_ROOT / "experiments" / "results" / run_id
    res = run_experiment(cfg, out)
    write_run(cfg, res, out)
    fitted = res["_fitted"]
    if fitted["category"] is None:
        raise SystemExit("config must enable category_head for a production model")

    args.model_dir.mkdir(parents=True, exist_ok=True)
    art = args.model_dir / f"scamshield-{args.version}.joblib"
    card_path = args.model_dir / f"scamshield-{args.version}.card.json"
    joblib.dump({"version": args.version, "features": fitted["features"], "binary": fitted["binary"],
                 "category": fitted["category"]}, art, compress=3)
    card = build_card(cfg, res, args.version, run_id)
    card["artifact"] = {"file": art.name, "size_kb": round(art.stat().st_size / 1024)}
    card_path.write_text(json.dumps(card, indent=2) + "\n")
    print(f"saved {art.name} ({card['artifact']['size_kb']} KB) + {card_path.name}; run {run_id}")


if __name__ == "__main__":
    main()
