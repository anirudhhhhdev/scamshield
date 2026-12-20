# Results

Every number here comes from a script run whose output is saved in `experiments/results/`; the folder is linked next to each table. **Synthetic** data (generated from templates) and **hand-written** test messages are labelled as such. Nothing here is measured on real Indian user messages: there is no such labelled set yet (see [data/realworld](../backend/data/realworld/README.md)).

## v2.0.0 → v2.1.0 (cleanup, 20 Dec 2026)

What changed in the model: a new `digital_arrest` synthetic category and more legit templates (generator 2.1), number-length buckets instead of "every digit → 0", and a learned score combiner instead of noisy-OR. See [HOW_IT_WORKS.md](HOW_IT_WORKS.md).

### Hand-written regression set (59 messages, written by hand, not real)

File: `backend/tests/data/handwritten_messages.jsonl`. The **holdout** split was written before any fix and scored once at the end; it was never used for tuning.

| Split | v2.0.0 (before) | v2.1.0 (after) |
|---|---|---|
| dev, all | 17/35 | **30/35** |
| holdout, all | 17/24 | **22/24** |
| holdout, scam messages | 11/12 | 12/12 |
| holdout, legit messages | 6/12 | 10/12 |

Before: [regression-baseline-v2.0.0-20261219-191142](../experiments/results/regression-baseline-v2.0.0-20261219-191142/summary.md) · After: [regression-final-v2.1.0-20261220-130505](../experiments/results/regression-final-v2.1.0-20261220-130505/summary.md). Steps in between: rules only on v2.0.0, dev 22/35 ([run](../experiments/results/regression-rules-only-v2.0.0-dev-20261220-123421/summary.md)); v2.1.0 with noisy-OR, dev 30/35 ([run](../experiments/results/regression-v2.1.0-buckets-dev-20261220-123820/summary.md)); learned combiner before the extortion rule, dev 29/35 ([run](../experiments/results/regression-v2.1.0-learned-dev-20261220-124249/summary.md)).

All 7 remaining failures are legit bank/UPI/ride alerts on which the system says **"We can't tell"** (the model is in its uncertain band). None of the 33 legit messages is called Scam.

### Main model on the test sets (model only, before rules)

| Test set | Metric | v2.0.0 | v2.1.0 |
|---|---|---|---|
| UCI SMS (real, 774) | P / R / F1 | 1.000 / 0.948 / 0.973 | 1.000 / 0.958 / **0.979** |
| UCI SMS (real, 774) | PR-AUC / ECE | 0.991 / 0.011 | 0.991 / 0.008 |
| all-scam-spam short (real, out-of-domain, 8,389) | F1 / ROC-AUC | 0.219 / 0.446 | 0.241 / 0.460 |
| synthetic test (held-out templates) | F1 | 0.961 (1,947 msgs) | 0.971 (2,346 msgs) |

The synthetic test set was regenerated with generator 2.1 (new category, new templates), so the two synthetic numbers are **not directly comparable**. Sources: [combined-train-v2.0.0-20260916-132846](../experiments/results/combined-train-v2.0.0-20260916-132846/) and [combined-buckets-train-v2.1.0-20261220-123754](../experiments/results/combined-buckets-train-v2.1.0-20261220-123754/) (shipped).

Number mode, chosen on **validation** ([zero](../experiments/results/combined-train-v2.1.0-20261220-123735/) vs [buckets](../experiments/results/combined-buckets-train-v2.1.0-20261220-123754/)): val F1 0.951 → 0.962, val PR-AUC 0.9853 → 0.9883. On synthetic test it is slightly **worse** (F1 0.977 → 0.971); UCI test F1 is 0.979 for both.

Category head (14 classes, synthetic labels): accuracy 0.782, macro-F1 0.685 on the v2.1 synthetic test (v2.0.0: 0.723 / 0.655 on 13 classes, different test set).

### Full system: score fusion (B7)

Compared in [fusion-v2.1.0-20261220-124028](../experiments/results/fusion-v2.1.0-20261220-124028/summary.md). The rule was fixed before looking at test: pick the learned combiner only if its out-of-fold validation log-loss is ≤ and PR-AUC ≥ noisy-OR's.

| | noisy-OR | learned (shipped) |
|---|---|---|
| validation log-loss / PR-AUC | 0.1377 / 0.9968 | **0.0445 / 0.9979** |
| cut-offs chosen on validation (Suspicious / Scam) | 59 / 60 | 85 / 86 |
| UCI test, flagged ≥ Suspicious: P / R / F1 | 0.989 / **0.938** / **0.963** | 0.989 / 0.906 / 0.946 |
| synthetic test, flagged ≥ Suspicious: P / R / F1 | 0.983 / 0.956 / 0.969 | **0.998** / 0.950 / **0.973** |
| out-of-domain, flagged ≥ Suspicious: recall | **0.127** | 0.040 |
| hand-written dev set | 30/35 | 30/35 |

**Learned won on validation, so it ships — but it is worse on real UCI recall (3 more spam messages missed) and much worse on out-of-domain email-style spam.** The validation set is mostly synthetic, so the combiner's weights fit synthetic data. This is recorded in the model card limitations and is the first thing to revisit when real data exists.

For comparison, v2.0.0's full system on UCI test (flagged ≥ Suspicious) was P 0.989 / R 0.948 / F1 0.968.

### Link and UPI checkers (B8, B9)

Unit tests, not metrics: `backend/tests/test_links.py`. Before, sbicard.com, hdfclife.com, amazonpay.in, kotaksecurities.com, paytmbank.com, icicidirect.com and axismf.com were all rated **high** risk; after, all are **low**. The phishing examples stay high. The six UPI handles @axisb, @ikwik, @naviaxis, @okbizaxis, @pingpay and @superyes went from medium to low.

---

# Earlier results (v2.0.0)

### Evaluation

Metrics, and why each one is used:
- **Precision / recall / F1** at an explicit, validation-chosen threshold. Accuracy is misleading at 13% spam.
- **PR-AUC**, which is more informative than ROC-AUC under class imbalance.
- **ROC-AUC.**
- **Confusion matrix.**
- **Brier score and ECE** (15 bins, with the reliability table), because the API exposes a probability.
- **Selective accuracy and coverage** for abstention, plus the full **risk–coverage curve**.
- **Expected cost** with a missed scam weighted 5× a false alarm, for choosing a cost-aware threshold.

How models are compared and tuned (`python -m ml.analysis`, see [Model selection](#model-selection-cross-validation-and-tuning)):
- **Stratified, group-aware 5-fold cross-validation** on the training split only (`StratifiedGroupKFold`: stratified by source × label, grouped by synthetic template so near-duplicates never straddle a fold; TF-IDF refit inside every fold).
- **Grid search** over feature set (word / char / word+char) × NB `alpha`, LogReg `C`, LinearSVC `C`, selected by mean PR-AUC.
- **Corrected resampled t-test** (Nadeau & Bengio) for "is model A really better than B?", because CV folds share training data.
- Figures: ROC (log-scale FPR), precision–recall, confusion matrices, reliability diagrams, threshold sweep with expected cost, risk–coverage.

The three evaluation tracks:

| Track | Train + tune | Question |
|---|---|---|
| A `syn2real` | synthetic | Does training on synthetic data transfer to real SMS? |
| B `real_uci` | UCI | How good is the pipeline on real data, and does real training transfer to our scam patterns? |
| C `combined` (shipped) | synthetic + UCI | Can one model handle both? |

Every track is tested on three sets:
- `synthetic_test`: held-out templates
- `uci_test`: real, 774 SMS
- `all_scam_spam_short`: real, out-of-domain email-like text, 8,389 rows

### Experiments

```bash
python experiments/run.py --config experiments/configs/syn2real.json
```

- Each run stores `metrics.json`, `config.json`, `env.json` (git commit, library versions, dataset hashes), `summary.md` and `errors_*.csv`.
- See [experiments/README.md](../experiments/README.md) for the run table.
- See [the three-track report](../experiments/reports/2026-09-16-three-tracks.md) for the write-up.

### Results (v2.0.0)

All numbers in this section come from runs on **2026-09-16** (and 2026-11-26 for model selection / DistilBERT) committed in `experiments/results/`. The model is `logreg_cal` at its validation-chosen threshold.

Sources: Track A [syn2real-20260916-131719](../experiments/results/syn2real-20260916-131719/), Track B [real_uci-20260916-131734](../experiments/results/real_uci-20260916-131734/), Track C (shipped v2.0.0) [combined-train-v2.0.0-20260916-132846](../experiments/results/combined-train-v2.0.0-20260916-132846/), calibration ablation [ablation_random_calib_folds-20260916-131947](../experiments/results/ablation_random_calib_folds-20260916-131947/), model selection [combined-analysis-20261126-140615](../experiments/results/combined-analysis-20261126-140615/), DistilBERT [combined-distilbert-20261126-141142](../experiments/results/combined-distilbert-20261126-141142/).

#### Real data (UCI SMS Spam, test split, 774 messages, 96 spam)

| Trained on | P | R | F1 | PR-AUC | ECE |
|---|---|---|---|---|---|
| Majority class (A) | 0.124 | 1.000 | 0.221 | 0.124 | 0.485 |
| Rules only | 0.722 | 0.271 | 0.394 | 0.294 | – |
| **Synthetic only (A)** | 0.148 | 0.771 | **0.249** | 0.226 | 0.377 |
| UCI only (B) | 0.990 | 0.979 | 0.984 | 0.995 | 0.011 |
| Synthetic + UCI (C, shipped) | 1.000 | 0.948 | 0.973 | 0.991 | 0.011 |
| C, full system (model + rules, flagged if Suspicious or Scam) | 0.989 | 0.948 | 0.968 | – | – |

#### Synthetic data (held-out templates, 1,947 messages): not evidence of real-world accuracy

| Trained on | P | R | F1 | PR-AUC |
|---|---|---|---|---|
| Rules only | 0.992 | 0.772 | 0.868 | 0.918 |
| Synthetic only (A) | 0.989 | 0.990 | 0.990 | 0.999 |
| UCI only (B) | 0.616 | 0.788 | 0.692 | 0.567 |
| Synthetic + UCI (C, shipped) | 0.942 | 0.980 | 0.961 | 0.993 |

The pattern head (13 classes, synthetic labels, shipped model) scores accuracy 0.723 and macro-F1 0.655.

#### Baselines (Track C, F1 on test)

| Model | synthetic_test | uci_test |
|---|---|---|
| Majority class | 0.000 | 0.000 |
| Rules only | 0.868 | 0.394 |
| TF-IDF + MultinomialNB | 0.948 | 0.925 |
| LogReg, no class weight | 0.955 | 0.973 |
| LogReg, balanced, uncalibrated | 0.959 | 0.973 |
| **LogReg, balanced, calibrated (shipped)** | **0.961** | **0.973** |
| LinearSVC + calibration | 0.962 | 0.984 |

#### Calibration (Track C, ECE)

| Set | Uncalibrated | Calibrated, template-grouped folds | Calibrated, random folds (ablation) |
|---|---|---|---|
| val | 0.062 | **0.050** | 0.123 |
| UCI test | 0.025 | **0.011** | 0.148 |
| synthetic test | 0.078 | 0.075 | 0.177 |

#### Out-of-domain (all-scam-spam short, 8,389 rows)

The shipped model scores F1 0.219 and ROC-AUC 0.446, which is no better than chance. The app should not be used on email text.

#### Operating points (v2.0.0, chosen on validation)

| Setting | Value |
|---|---|
| Model threshold | 0.496 |
| Suspicious | score ≥ 60 (val recall ≥ 0.95) |
| Scam | score ≥ 71 (val precision ≥ 0.97) |
| Uncertain band | p in 0.196–0.796 |

- The uncertain band gives val coverage 0.81 and selective accuracy 0.966. That is **below** the 0.98 target, and the card records this.
- On the UCI test set, the API would abstain on 6 of 774 messages. On the synthetic test set, 324 of 1,947.

#### Model selection: cross-validation and tuning

Run `combined-analysis-20261126-140615`: 5-fold `StratifiedGroupKFold` on train only, 225 fits. Full write-up: [classical vs transformer report](../experiments/reports/2026-11-26-classical-vs-transformer.md).

| Model | Best features / params | CV PR-AUC | CV F1 |
|---|---|---|---|
| MultinomialNB | word+char, α = 0.1 | 0.980 ± 0.012 | 0.898 ± 0.033 |
| LogisticRegression | word+char, C = 1 | 0.969 ± 0.022 | 0.902 ± 0.025 |
| LinearSVC | word+char, C = 0.03 | 0.969 ± 0.022 | 0.894 ± 0.022 |

- No difference is significant (corrected resampled t-test: LogReg − NB PR-AUC p = 0.22, LogReg − SVM F1 p = 0.15).
- word+char ≥ char > word for every model.
- NB ranks well in CV but is worse on real UCI test (F1 0.925) and badly over-confident (val-optimal threshold 0.049).
- CV prefers C = 1. On test, the shipped C = 4 is equal or better (UCI F1 0.973 vs 0.968), so v2.0.0 is kept.

![CV PR-AUC](../experiments/results/combined-analysis-20261126-140615/figures/cv_pr_auc.png)

#### Threshold optimisation (UCI test, thresholds chosen on val)

| Rule | t | [[TN, FP], [FN, TP]] | P / R | synthetic FPR |
|---|---|---|---|---|
| max F1 | 0.49 | [[678, 0], [6, 90]] | 1.000 / 0.938 | 0.11 |
| recall ≥ 0.95 | 0.45 | [[678, 0], [5, 91]] | 1.000 / 0.948 | 0.11 |
| min expected cost (missed scam = 5 × false alarm) | 0.12 | [[672, 6], [2, 94]] | 0.940 / 0.979 | 0.45 |

The cost-optimal threshold catches 4 more real spams for 6 false alarms, but flags 45% of legitimate synthetic messages. The app gets extra recall from the separate *Suspicious* tier instead of lowering the Scam threshold.

![Threshold sweep](../experiments/results/combined-analysis-20261126-140615/figures/threshold_sweep_val.png)

#### Classical vs DistilBERT

`distilbert-base-uncased` was fully fine-tuned on the same splits: 3 epochs, best epoch by val PR-AUC, 13 min on 4 CPUs. It used the same val-chosen max-F1 threshold rule.

| | TF-IDF + LogReg (shipped) | DistilBERT | DistilBERT int8 |
|---|---|---|---|
| UCI test P / R / F1 | 1.000 / 0.948 / **0.973** | 1.000 / 0.896 / 0.945 | 1.000 / 0.750 / 0.857 |
| UCI test PR-AUC / ECE | 0.991 / 0.011 | **0.999 / 0.005** | 0.999 / – |
| Synthetic test F1 / PR-AUC | **0.961** / 0.993 | 0.956 / **0.995** | 0.826 / 0.990 |
| Out-of-domain ROC-AUC | 0.45 | 0.50 | – |
| Latency p50, 1 CPU thread | **2.2 ms** | 41.9 ms | 12.6 ms |
| Artifact / peak RAM | **2.4 MB / 175 MB** | 269 MB / 964 MB | 139 MB / – |
| Explanation | exact, ~1 ms | occlusion, ~15 passes, ~0.6 s | – |

- DistilBERT ranks slightly better.
- Its scores are saturated near 0 and 1, so the val-chosen threshold (0.999) misses UCI spams at p 0.73–0.89.
- Temperature scaling (T = 2.68) fitted on the mixed val set made test ECE **worse** (UCI 0.005 → 0.047).
- int8 quantisation keeps PR-AUC but shifts the logits, so the fp32 threshold loses a quarter of the scams.
- Both models miss the same Hinglish sextortion messages. The bottleneck is data, not capacity.

![TF-IDF vs DistilBERT on UCI](../experiments/results/combined-distilbert-20261126-141142/figures/roc_pr_uci_test.png)

### Error Analysis

These patterns come from `experiments/results/combined-train-v2.0.0-20260916-132846/errors_*.csv`.

- **False positives (synthetic test: 75)**
  - The top 25 all come from one unseen legitimate template: "Money received! Rs X from NAME (upi-id) credited to your BANK account. UPI Ref N" (p 0.69–0.83).
  - The features that push them are the digit-shape n-grams `000` / `0000` / `00000` and "account".
  - Mapping every digit to `0` makes long amounts and reference numbers look like the big amounts in scam templates. A number-length bucket would be the next thing to try.
- **False negatives (synthetic test: 25)**
  - Mostly Hinglish: "…OTP aa gaya, please bhej do jaldi" (p ≈ 0.1) and "Tumhari video mere paas hai … bhejo warna…".
  - Casual words (`do`, `mere`, `ko`) carry negative weight after training on UCI chat messages.
  - The rules catch the OTP request (safety floor → Suspicious). The Hinglish sextortion wording has no rule and is still missed.
- **UCI test: 0 false positives, 5 false negatives.** All are chatty marketing ("Will u meet ur dream partner soon? … txt HORO", "Are you unique enough?") that reads like a personal message. UCI labels this as spam; ScamShield's notion of "scam" arguably would not.
