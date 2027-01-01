# Experiments

Each experiment is one JSON config. A run of that config trains every model on the same features and splits, then evaluates them all on the same test sets.

## How to run

The runner needs Python on the path with the backend requirements installed. Run it from the repo root:

```bash
python -m ml.data.registry          # run from backend/: downloads UCI + all-scam-spam, builds data/processed/*.csv
python experiments/run.py --config experiments/configs/syn2real.json
python experiments/run.py --config experiments/configs/real_uci.json
cd backend && python -m ml.train    # the "reported-plus-indic" config (v2.3.0) + saves the production artifact
```

A run writes `experiments/results/<name>-<UTC timestamp>/`, which contains:

| File | What it holds |
|---|---|
| `metrics.json` | Every model's val + test metrics: P/R/F1, ROC-AUC, PR-AUC, confusion matrix, Brier, ECE, reliability table. Also the full-system metrics, operating points, category head and error summary. |
| `config.json` | Exact config used |
| `env.json` | UTC timestamp, git commit (+ dirty flag), Python / scikit-learn / numpy / scipy / joblib versions, preprocessing version |
| `summary.md` | Human-readable tables |
| `errors_<test_set>.csv` | Top-25 false positives and false negatives of the main model, with the n-gram features that pushed each one |

Dataset names, hashes and row counts are recorded under `metrics.json → data`. They are copied from `backend/data/manifest.json`.

## How to add an experiment

1. Copy a config in `configs/` and change `name`, `train`, `val`, `test_sets`, `models` or `model_params`.
   - Datasets are referenced by manifest name: see `backend/data/manifest.json`.
   - Splits are `train` / `val` / `test`.
2. To add a new dataset, write a loader in `backend/ml/data/` that returns `Record`s (see `schema.py`) and register it in `registry.py`.
3. Run the config. Commit the results folder only if the run finished and used committed code (`env.json → git_dirty: false`).

## Rules the runner enforces
- Features, models and the category head are fit on **train** only.
- Thresholds, the Safe/Suspicious/Scam operating points and the abstention band are chosen on **val** only.
- **Test** is scored once.
- Calibrated models use GroupKFold on template ids, so a synthetic template never sits on both sides of a calibration fold.

## Runs (2027-01-01, fewer false alarms)

| Run | What it shows |
|---|---|
| `lodo_base-*`, `lodo_pairs-*`, `fusion-vlodo_*` | Trained without `ushaar_ai_written`, without and with the new look-alike messages |
| `lookalike-pairs-train-v2.4.0-*`, `fusion-v2.4.0-*`, `system-val-v2.4.0-*` | Two candidates for 2.4.0, both rejected on validation. Only the first has a `system-val` folder |
| `false-alarms-*`, `system-val-v2.3.0-20270101-061633`, `system-test-v2.3.0-20270101-062011` | The "own place" rule that is live |

These runs were made before the code was committed (`git_dirty: true`).

## Runs (2026-12-30, model 2.3.0)

| Run | What it shows |
|---|---|
| `system-test-v2.1.0-20261230-135356` | The version that was live: 35% of real reported scam SMS flagged |
| `reported-sms-email-train-v2.2.0-20261230-134222` | Real reports added. Never released: too many false alarms on genuine-looking Indian messages |
| `reported-plus-indic-train-v2.3.0-20261230-134748` | The shipped classifier, eight models compared |
| `fusion-v2.3.0-20261230-135246` | Combiner and cut-offs |
| `system-val-v2.3.0-20261230-135309`, `system-test-v2.3.0-20261230-135356` | The whole shipped system on validation and test data |
| `report-v2.3.0-20261230-135505` | Cross-validation, classification reports, curves |
| `regression-v2.3.0-final-20261230-135329` | Hand-written messages |
| `data-audit-20261230-140133` | Data quality |

**Two honest notes.** Folders ending in `-first-cutoffs` come from a mistake: new cut-off targets had been chosen on validation data, but an
edit missed one line, so the test data was scored once with the old targets. The planned targets were then applied and nothing else
changed. And the v2.2.0 result on `indic_ai_written`, a test set, is what led to v2.3.0, so that set is no longer blind.

## Runs (2026-09-16)

| Run | Train / tune on | Main result | Folder |
|---|---|---|---|
| Track A: synthetic → real | synthetic only | Synthetic test F1 0.990; **real UCI test F1 0.249** | `results/syn2real-20260916-131719` |
| Track B: real → real | UCI only | UCI test F1 0.984; synthetic test F1 0.692 | `results/real_uci-20260916-131734` |
| Track C: combined (shipped model v2.0.0) | synthetic + UCI | Synthetic test F1 0.961; UCI test F1 0.973; all-scam-spam (email, out-of-domain) F1 0.219 | `results/combined-train-v2.0.0-20260916-132846` |
| Ablation: random calibration folds | same as C | logreg_cal val ECE 0.123 (grouped: 0.050) | `results/ablation_random_calib_folds-20260916-131947` |

| Classical analysis: 5-fold CV search + tuned NB / LogReg / SVM, thresholds, abstention, figures (2026-11-26) | synthetic + UCI | NB / LogReg / SVM tied in CV (p ≥ 0.15). Shipped C = 4 confirmed. Cost-optimal threshold 0.12. | `results/combined-analysis-20261126-140615` |
| DistilBERT fine-tune vs TF-IDF (2026-11-26) | synthetic + UCI | UCI F1 0.945 vs 0.973. PR-AUC 0.999 vs 0.991. 19× slower, 110× bigger. | `results/combined-distilbert-20261126-141142` |

The F1 values are for `logreg_cal` at its validation-chosen threshold. All baselines are in each run's `summary.md`.

The write-ups are in [`reports/2026-09-16-three-tracks.md`](reports/2026-09-16-three-tracks.md) and [`reports/2026-11-26-classical-vs-transformer.md`](reports/2026-11-26-classical-vs-transformer.md).

The 2026-11-26 runs come from `cd backend && python -m ml.analysis` and `python -m ml.transformer --tfidf-run <analysis folder>` (needs `requirements-ml.txt`).

Not run yet:
- **Genuine Indian messages:** no public set with a clear licence. `gandharvbakshi/SMS-dataset-OTP-OTP_INTENT_Phishing` is gated on Hugging Face.
- **Repeated seeds:** not run. Spread comes from 5-fold cross-validation, and whole-system rates have 95% Wilson ranges.
