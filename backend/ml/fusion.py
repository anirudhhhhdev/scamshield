"""B7: hand-tuned noisy-OR fusion vs a learned combiner of model + rules.

    python -m ml.fusion --model-version 2.3.0 [--save]

Noisy-OR (v2.0.0):  risk = 1 - (1 - 0.9 p) * (1 - R) * (1 - C)
    with hand-picked rule weights (R capped at 0.6). It assumes model and rules are independent,
    but both react to words like "OTP" and "KYC", so the same evidence is counted twice.

Learned combiner:   p_comb = sigmoid(b + a * logit(p) + sum_j w_j * flag_j)
    a logistic regression on [model logit, one 0/1 column per rule], fitted on the VALIDATION
    split (the model never saw it). The weights learn how much each rule adds *on top of* the
    model, so overlapping evidence is not double-counted.
    - Rules that fire fewer than MIN_HITS times on validation cannot be learned (e.g. the sender
      rule: the datasets have no sender). They keep their hand weight in a residual noisy-OR term.
    - Community reports never occur in the offline data either, so C stays a noisy-OR term:
      risk = 1 - (1 - p_comb) * (1 - R_residual) * (1 - C)

    - A learned weight below zero is set to 0 and the rest are refitted: "a red flag makes a message
      safer" would be impossible to explain to a user.

Rows are weighted so that scam and normal messages count equally inside every dataset (see
ml.experiment.row_weights) when the config asks for it.

Cut-offs (from v2.2.0), all chosen on validation:
    scam_score        at most 1.5% of normal messages reach it
    suspicious_score  at most 3% of normal messages reach it
    uncertain_score   at most 3% of scams stay below it. From here up to suspicious_score the app
                      says "we can't tell" instead of "safe"

    (Version 2.2.0 used 1% / 5% / 5%. With the better 2.3.0 model those targets left no uncertain zone and
    flagged 15% of the real normal SMS in validation, so they were tightened, again on validation only.)

Selection (declared before running): validation scores for the combiner are 5-fold
out-of-fold predictions. The combiner is kept only if its validation log-loss AND PR-AUC are both
no worse than noisy-OR's. Test sets and the hand-written regression set are only reported.
`--save` writes the chosen fusion into the model card; the API reads it from there.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, log_loss, roc_auc_score
from sklearn.model_selection import StratifiedKFold

from .evaluate import binary_metrics, false_alarm_threshold, missed_scam_threshold
from .experiment import row_weights, select

BACKEND = Path(__file__).resolve().parents[1]
RESULTS = BACKEND.parent / "experiments" / "results"
MIN_HITS = 20
EPS = 1e-4
FALSE_ALARM_SCAM, FALSE_ALARM_SUSPICIOUS, MISSED_SCAMS = 0.015, 0.03, 0.03


def rule_matrix(texts: list[str]) -> tuple[list[str], np.ndarray, list[set]]:
    from app.services.rules import check
    ids, rows, hits = None, [], []
    for t in texts:
        flags = check(t, None)[0]
        if ids is None:
            ids = [f["id"] for f in flags]
        h = {f["id"]: f["weight"] for f in flags if f["hit"]}  # id -> hand weight (as in the API)
        hits.append(h)
        rows.append([1.0 if i in h else 0.0 for i in ids])
    return ids, np.array(rows), hits


def logit(p: np.ndarray) -> np.ndarray:
    p = np.clip(p, EPS, 1 - EPS)
    return np.log(p / (1 - p))


def noisy_or(p: np.ndarray, texts: list[str]) -> np.ndarray:
    from ml.models import rules_eval
    R = np.array([r for r, _ in rules_eval(texts)])
    return 1 - (1 - 0.9 * p) * (1 - R)


class Combiner:
    def __init__(self, rule_ids: list[str], learn: list[str], C: float = 1.0):
        self.rule_ids, self.learn, self.C = rule_ids, learn, C
        self.cols = [rule_ids.index(r) for r in learn]
        self.lr = LogisticRegression(C=C, max_iter=1000)

    def X(self, p, F):
        return np.column_stack([logit(p), F[:, self.cols]])

    def fit(self, p, F, y, w=None):
        X = self.X(p, F)
        self.active = list(range(X.shape[1]))
        while True:
            self.lr.fit(X[:, self.active], y, sample_weight=w)
            bad = [c for c, k in zip(self.active, self.lr.coef_[0], strict=True) if c > 0 and k < 0]
            if not bad:
                return self
            self.active = [c for c in self.active if c not in bad]

    def weights(self) -> np.ndarray:
        full = np.zeros(1 + len(self.learn))
        full[self.active] = self.lr.coef_[0]
        return full

    def residual(self, texts_hits: list[dict]) -> np.ndarray:
        from app.services.analyzer import residual_rules
        return np.array([residual_rules(hs, self.learn) for hs in texts_hits])

    def predict(self, p, F, hits) -> np.ndarray:
        pc = self.lr.predict_proba(self.X(p, F)[:, self.active])[:, 1]
        return 1 - (1 - pc) * (1 - self.residual(hits))

    def to_card(self) -> dict:
        w = self.weights()
        return {"type": "learned", "intercept": round(float(self.lr.intercept_[0]), 5),
                "model_logit_weight": round(float(w[0]), 5),
                "rule_weights": {r: round(float(x), 5) for r, x in zip(self.learn, w[1:], strict=True)},
                "residual_rules": [r for r in self.rule_ids if r not in self.learn], "C": self.C,
                "fitted_on": "val", "min_hits": MIN_HITS}


def ops_from(y, s, w=None) -> dict:
    score = np.round(100 * np.asarray(s))  # the API compares the rounded score
    susp = int(false_alarm_threshold(y, score, FALSE_ALARM_SUSPICIOUS, w))
    scam = max(susp + 1, int(false_alarm_threshold(y, score, FALSE_ALARM_SCAM, w)))
    return {"suspicious_score": susp, "scam_score": scam,
            "uncertain_score": min(susp, int(missed_scam_threshold(y, score, MISSED_SCAMS, w)))}


def val_scores(y, s, w=None) -> dict:
    s = np.clip(s, EPS, 1 - EPS)
    return {"log_loss": round(float(log_loss(y, s, sample_weight=w)), 4),
            "brier": round(float(brier_score_loss(y, s, sample_weight=w)), 4),
            "pr_auc": round(float(average_precision_score(y, s, sample_weight=w)), 4),
            "roc_auc": round(float(roc_auc_score(y, s, sample_weight=w)), 4)}


def system_metrics(y, s, ops, hits) -> dict:
    from app.services.analyzer import verdict_for
    score = np.round(100 * s)
    v = np.array([verdict_for(sc, ops, set(h)) for sc, h in zip(score, hits, strict=False)])
    flagged = (v != "Safe").astype(float)
    return {"flag_if_suspicious_or_scam": binary_metrics(y, flagged, 0.5, probabilistic=False),
            "flag_if_scam": binary_metrics(y, (v == "Scam").astype(float), 0.5, probabilistic=False),
            "verdict_counts": {k: int((v == k).sum()) for k in ("Safe", "Suspicious", "Scam")}}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model-version", default="2.3.0")
    ap.add_argument("--config", type=Path, default=BACKEND.parent / "experiments" / "configs" / "reported-plus-indic.json")
    ap.add_argument("--model-dir", type=Path, default=BACKEND / "models")
    ap.add_argument("--results-dir", type=Path, default=RESULTS)
    ap.add_argument("--save", action="store_true", help="write the chosen fusion into the model card")
    args = ap.parse_args()

    from app.services.classifier import ScamModel, artifact_paths
    art, card_path = artifact_paths(args.model_version, args.model_dir)
    model = ScamModel(art, card_path)
    cfg = json.loads(args.config.read_text())

    def probs(rows):
        return model.binary.predict_proba(model.features.transform([r["text"] for r in rows]))[:, 1]

    val = select(cfg["val"])
    yv = np.array([r["label_binary"] for r in val])
    tv = [r["text"] for r in val]
    pv = probs(val)
    w = row_weights(val) if cfg.get("row_weighting") == "per_source" else None
    rule_ids, Fv, hv = rule_matrix(tv)
    counts = dict(zip(rule_ids, Fv.sum(0).astype(int).tolist(), strict=False))
    learn = [r for r in rule_ids if counts[r] >= MIN_HITS]

    # validation: noisy-OR needs no fitting; the combiner is scored out-of-fold
    s_no = noisy_or(pv, tv)
    oof = np.zeros(len(yv))
    for tr, te in StratifiedKFold(5, shuffle=True, random_state=42).split(Fv, yv):
        c = Combiner(rule_ids, learn).fit(pv[tr], Fv[tr], yv[tr], None if w is None else w[tr])
        oof[te] = c.predict(pv[te], Fv[te], [hv[i] for i in te])
    val_no, val_lc = val_scores(yv, s_no, w), val_scores(yv, oof, w)
    keep_learned = val_lc["log_loss"] <= val_no["log_loss"] and val_lc["pr_auc"] >= val_no["pr_auc"]
    final = Combiner(rule_ids, learn).fit(pv, Fv, yv, w)
    ops = {"noisy_or": ops_from(yv, s_no, w), "learned": ops_from(yv, oof, w)}

    report = {"model_version": args.model_version, "rule_hits_on_val": counts, "learned_rules": learn,
              "val": {"noisy_or": val_no, "learned_oof": val_lc}, "operating_points": ops,
              "choice": "learned" if keep_learned else "noisy_or",
              "selection_rule": "learned only if val OOF log-loss <= and PR-AUC >= noisy-OR", "test": {},
              "combiner": final.to_card()}
    for name, specs in cfg["test_sets"].items():
        rows = select(specs)
        y = np.array([r["label_binary"] for r in rows])
        t = [r["text"] for r in rows]
        p = probs(rows)
        _, F, h = rule_matrix(t)
        s1, s2 = noisy_or(p, t), final.predict(p, F, h)
        report["test"][name] = {"noisy_or": val_scores(y, s1) | system_metrics(y, s1, ops["noisy_or"], h),
                                "learned": val_scores(y, s2) | system_metrics(y, s2, ops["learned"], h)}

    # hand-written regression set: DEV only (the holdout is scored once, at the very end)
    from app.services.analyzer import analyze
    from ml.regression import load, passes
    reg = {}
    for fusion in ("noisy_or", "learned"):
        model.card["fusion"] = final.to_card() if fusion == "learned" else None
        model.ops.update(ops[fusion])
        res = {"dev": []}
        for case in load("dev"):
            ok, _ = passes(case, analyze(case["text"], case.get("sender"), {}, model))
            res[case["split"]].append(ok)
        reg[fusion] = {k: f"{sum(v)}/{len(v)}" for k, v in res.items()}
    report["regression_set"] = reg

    out = args.results_dir / f"fusion-v{args.model_version}-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    out.mkdir(parents=True, exist_ok=True)
    (out / "fusion.json").write_text(json.dumps(report, indent=2) + "\n")
    lines = [f"# Fusion comparison, model {args.model_version}", "", f"Choice: **{report['choice']}** "
             f"({report['selection_rule']})", "", "## Validation (combiner: 5-fold out-of-fold)", "",
             "| fusion | log-loss | Brier | PR-AUC | ROC-AUC |", "|---|---|---|---|---|"]
    for k, v in report["val"].items():
        lines.append(f"| {k} | {v['log_loss']} | {v['brier']} | {v['pr_auc']} | {v['roc_auc']} |")
    lines += ["", f"Operating points chosen on val: {json.dumps(ops)}", "", "## Test sets", "",
              "| set | fusion | log-loss | PR-AUC | flag>=Suspicious P / R / F1 | flag=Scam P / R / F1 | verdicts |",
              "|---|---|---|---|---|---|---|"]
    for name, d in report["test"].items():
        for k, v in d.items():
            a, b = v["flag_if_suspicious_or_scam"], v["flag_if_scam"]
            lines.append(f"| {name} | {k} | {v['log_loss']} | {v['pr_auc']} | {a['precision']:.3f} / {a['recall']:.3f} / "
                         f"{a['f1']:.3f} | {b['precision']:.3f} / {b['recall']:.3f} / {b['f1']:.3f} | {v['verdict_counts']} |")
    lines += ["", "## Hand-written regression set, dev split (not real data)", "", "| fusion | dev |", "|---|---|"]
    lines += [f"| {k} | {v['dev']} |" for k, v in reg.items()]
    lines += ["", "## Learned weights", "", "```", json.dumps(final.to_card(), indent=2), "```"]
    (out / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:12]))
    print(f"wrote {out}")

    if args.save:
        card = json.loads(card_path.read_text())
        if report["choice"] == "learned":
            card["fusion"] = final.to_card() | ops["learned"] | {"comparison_run": out.name}
        else:
            card["fusion"] = {"type": "noisy_or", "comparison_run": out.name}
        card["operating_points"].update(ops[report["choice"]])
        card["operating_points"]["rules"] = {
            "scam": f"lowest score that at most {FALSE_ALARM_SCAM:.1%} of normal validation messages reach",
            "suspicious": f"lowest score that at most {FALSE_ALARM_SUSPICIOUS:.0%} of normal validation messages reach",
            "uncertain_score": f"highest score that at most {MISSED_SCAMS:.0%} of validation scams stay below; "
                               "from here to the suspicious cut-off the app says it cannot tell"}
        card["operating_points"].pop("val_selective", None)
        for name, d in report["test"].items():  # the training run scored noisy-OR; these are the shipped numbers
            m = d[report["choice"]]
            card["metrics"]["full_system_test"][name] = {
                k: {x: m[k][x] for x in ("precision", "recall", "f1", "false_positive_rate")}
                for k in ("flag_if_suspicious_or_scam", "flag_if_scam")} | {"verdict_counts": m["verdict_counts"]}
        card_path.write_text(json.dumps(card, indent=2) + "\n")
        print(f"saved fusion '{report['choice']}' into {card_path.name}")


if __name__ == "__main__":
    main()
