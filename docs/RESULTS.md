# Results

Every number here comes from a script run whose output is saved in `experiments/results/`; the folder is linked next to each table. **Synthetic** data (generated from templates) and **hand-written** test messages are labelled as such. Some of the reported scam SMS name Indian banks, but genuine Indian bank, courier and shop messages are missing from public data.

## Fewer false alarms (1 Jan 2027)

**Why:** genuine messages such as "KYC is due, visit your home branch" were called a scam, because the model learned "KYC" as a scam word.
**What changed:** a message flagged only by the model (or by plain urgency) is now "Uncertain" when it only sends you to your own branch, an
office or the official app, and contains no link, number, code or request to reply (`app/services/own_place.py`). The model is the same.

| Test messages | Kind | Flagged before | Flagged now (95% range) |
|---|---|---|---|
| AI-written, other author, normal (783) | synthetic | 16.9% | **15.4%** (13.1 to 18.1) |
| AI-written, other author, scam (797) | synthetic | 86.8% | 86.6% (84.0 to 88.8), slightly worse |
| Reported SMS, scam (941) | real | 85.7% | 85.5% (83.2 to 87.6), slightly worse |

The other test sets did not change, and no scam moved to "likely legitimate" ([before](../experiments/results/system-test-v2.3.0-20261231-214857/summary.md),
[now](../experiments/results/system-test-v2.3.0-20270101-062011/summary.md)). The gain is small: most false alarms remain.

**What was tried first and rejected**, on validation data:

- *No warning sign at all → uncertain.* 553 of 942 real scams are caught by the model alone, and even a narrow version lost 38 of them for one false alarm fewer.
- *Training on 1,902 new synthetic look-alikes* (`lookalike_pairs`, version 2.4.0). With that other author's 5,644 messages kept out of training, false alarms on them fell
  from 27.5% to 25.2%. In the full model it cost too much: real scam SMS flagged fell from 84.5% to 81.3%
  ([2.3.0](../experiments/results/system-val-v2.3.0-20270101-061218/summary.md), [2.4.0](../experiments/results/system-val-v2.4.0-20270101-061218/summary.md)). Without the
  new messages in validation, three more scam e-mails were missed and unseen look-alikes did not improve. Version 2.4.0 was not released.
- Raw output of the other attempts: [false-alarm-attempts](../experiments/results/false-alarm-attempts-20270101/summary.md).

The limits were fixed before 2.4.0 was trained: at most 1 point fewer scams flagged on any real validation set, at most 1.5 points on the reported SMS test. The new rule's wording was
developed on training and validation messages, and the whole system was scored on the test data once. (`ml.train` also prints classifier scores on the test sets for each trained candidate; they were not used to choose.)

On 40 messages written by hand for this work ([run](../experiments/results/false-alarms-v2.3.0-20270101-062247/summary.md)) the rule changed one of the false alarms.

## Indian scripts and screenshots (31 Dec 2026)

**Why:** a Telugu scam got "Uncertain", because the model only knows English and Hinglish. **What changed:** hand-made word lists
(`app/services/indic.py`) look for scam signs in eleven languages; the model is not used for these messages.

| Messages | Kind | Flagged before | Flagged now (95% range) | Called likely legitimate, before → now |
|---|---|---|---|---|
| Hindi scam (86) | synthetic | 31.4% | **73.3%** (63.0 to 81.5) | 1 → 0 |
| Hindi normal (72) | synthetic | 1.4% | 4.2% (1.4 to 11.6), worse | 0 → 0 |
| Bengali scam (179) | real and written, Bangladesh | 11.7% | **53.6%** (46.3 to 60.8) | 6 → 0 |
| Bengali normal (206) | same | 0% | 2.4% (1.0 to 5.6), worse | 0 → 0 |
| Bengali adverts (96) | same | 20.8% | 0% (0 to 3.9) | 2 → 0 |
| Nine languages, scam (450) | synthetic, machine-translated | 22.7% | **64.4%** (59.9 to 68.7) | 11 → 0 |
| Nine languages, normal (450) | same | 0% | 5.1% (3.4 to 7.5), worse | 1 → 0 |

Runs: [before](../experiments/results/indic-test-before-20261231-215641/summary.md), [now](../experiments/results/indic-test-after-20261231-215645/summary.md), with each language on its own. How to read this:

- **The practice numbers were much better**, as expected: 88.2% of the translated scams and 60.3% of the Bengali scams that the lists were written with
  ([practice, before](../experiments/results/indic-practice-before-20261231-213045/summary.md), [now](../experiments/results/indic-practice-after-20261231-215044/summary.md)).
- The word lists were finished before the translated test messages were made, and were not changed afterwards.
- **Hindi is not a fully blind test.** Its result was seen once while the lists were being written, and one of its messages, a genuine "do not share your OTP",
  showed a bug that was then fixed.
- The 450 + 450 translated messages are the same 100 English messages in nine languages, so the real uncertainty is larger than the range shows.
- No native speaker has checked the lists or the translations.

The larger set that contains the Hindi messages (`indic_ai_written`, 1,580 messages) went from 82.3% to 86.8% of scams flagged and from 16.6% to 16.9% of
normal messages flagged. The other test sets gave exactly the same results as before ([run](../experiments/results/system-test-v2.3.0-20261231-214857/summary.md)).

**Screenshot reader**, on 144 made-up screenshots in 12 languages: 97.3% (light), 97.7% (dark) and 98.1% (small, compressed) of the characters were right; the
worst were Urdu (89 to 93%) and Odia (93 to 96%). 141 of 144 got the same answer as the typed text ([run](../experiments/results/ocr-synthetic-20261231-214107/summary.md)).

## v2.1.0 → v2.3.0 (real reported scams, 30 Dec 2026)

**Why:** scored on real scam SMS reported by the public, v2.1.0 flagged only 35% of them. It had been trained on templates and 2011 SMS.
**What changed:** real reported SMS and e-mails and one AI-written Indian set in training; equal weight for scam and normal messages inside
each dataset; new cut-offs; a rule for e-mail addresses.

### Whole system on test data

| Set | Data | Messages | Flagged, v2.1.0 | Flagged, v2.3.0 (95% range) | Uncertain | Called safe |
|---|---|---|---|---|---|---|
| Reported SMS | real scam | 941 | 35.2% | **85.7%** (83.3 to 87.8) | 27.8 → 6.6% | 37.0 → 7.8% |
| Reported SMS | real normal | 92 | 3.3% | 8.7% (4.5 to 16.2) worse | 13.0 → 4.3% | 83.7 → 87.0% |
| E-mails | real scam | 198 | 61.1% | **96.0%** (92.2 to 97.9) | 18.7 → 3.0% | 20.2 → 1.0% |
| E-mails | real normal | 251 | 7.2% | 0.8% (0.2 to 2.9) | 29.5 → 1.6% | 63.3 → 97.6% |
| UCI SMS | real spam | 96 | 90.6% | 90.6% (83.1 to 95.0) | 7.3 → 4.2% | 2.1 → 5.2% worse |
| UCI SMS | real normal | 678 | 0.1% | 0.3% (0.1 to 1.1) | 2.4 → 2.5% | 97.5 → 97.2% |
| Our templates | synthetic scam | 1,353 | 95.0% | 96.6% (95.5 to 97.4) | 3.4 → 0.1% | 1.6 → 3.2% worse |
| Our templates | synthetic normal | 993 | 0.3% | 1.5% (0.9 to 2.5) worse | 25.0 → 6.5% | 74.7 → 92.0% |
| AI-written, hard set | synthetic scam | 67 | 85.1% | 89.5% (80.0 to 94.8) | 10.4 → 4.5% | 4.5 → 6.0% worse |
| AI-written, hard set | synthetic normal | 77 | 18.2% | 10.4% (5.4 to 19.2) | 26.0 → 13.0% | 55.8 → 76.6% |
| AI-written, other author | synthetic scam | 797 | 76.5% | 82.3% (79.5 to 84.8) | 13.7 → 11.7% | 9.8 → 6.0% |
| AI-written, other author | synthetic normal | 783 | 10.6% | 16.6% (14.2 to 19.4) worse | 38.1 → 17.5% | 51.3 → 65.9% |

Runs: [v2.1.0](../experiments/results/system-test-v2.1.0-20261230-135356/summary.md), [v2.3.0](../experiments/results/system-test-v2.3.0-20261230-135356/summary.md).
E-mail scores are optimistic: the scams are from 2015 to 2025 and the normal mails are office mails from 2000 to 2002.

### Classifier alone on test data (v2.3.0)

| Test set | Precision | Recall | F1 | F1 of v2.1.0 | PR-AUC | ECE |
|---|---|---|---|---|---|---|
| Reported SMS (real) | 0.985 | 0.948 | 0.966 | not measured | 0.996 | 0.099 |
| E-mails (real) | 0.975 | 0.990 | 0.983 | not measured | 0.998 | 0.028 |
| UCI SMS (real) | 0.901 | 0.948 | **0.924** | 0.979, **now worse** | 0.985 | 0.027 |
| all-scam-spam short (real, other domain) | 0.778 | 0.384 | 0.514 | 0.241 | 0.694 | 0.217 |
| Our templates (synthetic) | 0.934 | 0.980 | 0.956 | 0.971 | 0.995 | 0.051 |
| AI-written, other author (synthetic) | 0.747 | 0.918 | 0.824 | not measured | 0.902 | 0.086 |
| AI-written, hard set (synthetic) | 0.808 | 0.940 | 0.869 | not measured | 0.964 | 0.083 |

Run: [training run](../experiments/results/reported-plus-indic-train-v2.3.0-20261230-134748/summary.md). Scam type (14 types, synthetic): accuracy 0.764,
macro-F1 0.673 (v2.1.0: 0.782 and 0.685). The [report](../experiments/results/report-v2.3.0-20261230-135505/summary.md) uses the threshold rounded to four
digits, so one UCI message falls on the other side there (F1 0.919).

### Which model? (validation data)

| Model | F1 | PR-AUC |
|---|---|---|
| Logistic regression, not calibrated | 0.974 | 0.9952 |
| Linear SVM, calibrated | 0.974 | 0.9951 |
| **Logistic regression, calibrated (used)** | 0.972 | 0.9945 |
| Naive Bayes | 0.958 | 0.9915 |
| Random Forest | 0.945 | 0.9882 |
| Gradient Boosting | 0.945 | 0.9870 |
| Rules only | 0.736 | 0.8080 |
| Always "scam" | 0.709 | |

### 5-fold cross-validation of the classifier (cut-off 0.5)

| Dataset | Recall | F1 | False alarms | ROC-AUC |
|---|---|---|---|---|
| Reported SMS | 0.896 ± 0.006 | 0.940 ± 0.004 | 0.127 ± 0.020 | 0.957 |
| E-mails | 0.980 ± 0.009 | 0.984 ± 0.005 | 0.010 ± 0.002 | 0.998 |
| UCI SMS | 0.902 ± 0.021 | 0.911 ± 0.013 | 0.011 ± 0.002 | 0.989 |
| Our templates (synthetic) | 0.971 ± 0.029 | 0.953 ± 0.024 | 0.084 ± 0.044 | 0.990 |
| AI-written (synthetic) | 0.977 ± 0.006 | 0.973 ± 0.004 | 0.018 ± 0.004 | 0.998 |

Classification reports, confusion matrices and curves are in the [report folder](../experiments/results/report-v2.3.0-20261230-135505/).

### Combiner and hand-written messages

- The learned combiner beat the hand-weighted formula on validation: log-loss 0.124 against 0.165, PR-AUC 0.9903 against 0.9898
  ([run](../experiments/results/fusion-v2.3.0-20261230-135246/summary.md)). On the AI-written test sets it gives more false alarms than the formula.
- Hand-written messages: development 30/35 → 33/35, held-out 22/24 → 23/24
  ([run](../experiments/results/regression-v2.3.0-final-20261230-135329/summary.md)).

### What went wrong on the way

- **v2.2.0 was never released.** Without the AI-written Indian set, it flagged 34.9% of the genuine-looking messages by the other author,
  because it had learned "bank words mean scam". That test result led to the extra training set, so this test set is **no longer blind**.
- **Test data was scored twice for v2.3.0.** The new cut-off targets (1.5%, 3%, 3%) were chosen on validation, but an edit missed one line and
  the first run used the old ones. The planned targets were then applied and nothing else changed. Both runs are kept; the first ends in
  `-first-cutoffs`.
- **Overlap:** 18 UCI test rows have the same letters as a training row. Without them the system flags 89.0% instead of 90.6% of UCI spam
  ([audit](../experiments/results/data-audit-20261230-140133/summary.md)). The other sets change by at most one percentage point.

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
