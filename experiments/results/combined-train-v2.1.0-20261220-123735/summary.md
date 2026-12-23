# combined

Track C - production recipe: train on synthetic + UCI train, tune on synthetic + UCI val, test on each source separately.

Sizes: {'train': 10135, 'val': 2268, 'synthetic_test': 2346, 'uci_test': 774, 'all_scam_spam_short': 8389, 'n_features': 32000}

Threshold for each model chosen on the validation split; test metrics at that threshold.

## Test set `synthetic_test`

| model | P | R | F1 | ROC-AUC | PR-AUC | Brier | ECE | thr |
|---|---|---|---|---|---|---|---|---|
| majority | 0.000 | 0.000 | 0.000 | 0.5 | 0.5767 | 0.2743 | 0.1738 | 0.500 |
| rules_only | 0.991 | 0.853 | 0.917 | 0.9218 | 0.9352 | None | None | 0.100 |
| nb | 0.907 | 0.967 | 0.936 | 0.9902 | 0.9937 | 0.0494 | 0.0491 | 0.015 |
| logreg_noweight | 0.959 | 0.992 | 0.975 | 0.9973 | 0.9982 | 0.0306 | 0.083 | 0.293 |
| logreg_uncal | 0.970 | 0.993 | 0.981 | 0.9978 | 0.9985 | 0.0272 | 0.0808 | 0.338 |
| logreg_cal | 0.974 | 0.980 | 0.977 | 0.9967 | 0.9977 | 0.0308 | 0.0667 | 0.509 |
| linsvc_cal | 0.969 | 0.979 | 0.974 | 0.9963 | 0.9974 | 0.0344 | 0.0766 | 0.531 |

Full system (logreg_cal + rules): flag≥Suspicious P=0.991 R=0.965 F1=0.978; flag=Scam P=0.994 R=0.957 F1=0.975; verdicts {'Safe': 1028, 'Suspicious': 15, 'Scam': 1303}; abstention {'abstained': 271, 'coverage': 0.8845, 'model_accuracy_on_covered': 0.986}

## Test set `uci_test`

| model | P | R | F1 | ROC-AUC | PR-AUC | Brier | ECE | thr |
|---|---|---|---|---|---|---|---|---|
| majority | 0.000 | 0.000 | 0.000 | 0.5 | 0.124 | 0.1864 | 0.2789 | 0.500 |
| rules_only | 0.684 | 0.271 | 0.388 | 0.6228 | 0.2757 | None | None | 0.100 |
| nb | 0.900 | 0.938 | 0.918 | 0.9811 | 0.9586 | 0.0171 | 0.0185 | 0.015 |
| logreg_noweight | 0.989 | 0.958 | 0.974 | 0.9943 | 0.9912 | 0.0065 | 0.0234 | 0.293 |
| logreg_uncal | 0.989 | 0.969 | 0.979 | 0.9944 | 0.9913 | 0.006 | 0.025 | 0.338 |
| logreg_cal | 1.000 | 0.958 | 0.979 | 0.9937 | 0.991 | 0.0048 | 0.0087 | 0.509 |
| linsvc_cal | 1.000 | 0.958 | 0.979 | 0.9952 | 0.9919 | 0.0035 | 0.0083 | 0.531 |

Full system (logreg_cal + rules): flag≥Suspicious P=0.989 R=0.948 F1=0.968; flag=Scam P=1.000 R=0.948 F1=0.973; verdicts {'Safe': 682, 'Suspicious': 1, 'Scam': 91}; abstention {'abstained': 8, 'coverage': 0.9897, 'model_accuracy_on_covered': 0.9974}

## Test set `all_scam_spam_short`

| model | P | R | F1 | ROC-AUC | PR-AUC | Brier | ECE | thr |
|---|---|---|---|---|---|---|---|---|
| majority | 0.000 | 0.000 | 0.000 | 0.5 | 0.4281 | 0.2455 | 0.0251 | 0.500 |
| rules_only | 0.393 | 0.076 | 0.127 | 0.495 | 0.4443 | None | None | 0.100 |
| nb | 0.351 | 0.257 | 0.296 | 0.4411 | 0.3946 | 0.4259 | 0.4168 | 0.015 |
| logreg_noweight | 0.389 | 0.311 | 0.346 | 0.4715 | 0.3976 | 0.3523 | 0.3031 | 0.293 |
| logreg_uncal | 0.380 | 0.323 | 0.349 | 0.465 | 0.3942 | 0.354 | 0.3034 | 0.338 |
| logreg_cal | 0.316 | 0.167 | 0.219 | 0.4537 | 0.3866 | 0.3973 | 0.3597 | 0.509 |
| linsvc_cal | 0.321 | 0.169 | 0.222 | 0.4567 | 0.3866 | 0.3987 | 0.3636 | 0.531 |

Full system (logreg_cal + rules): flag≥Suspicious P=0.293 R=0.125 F1=0.176; flag=Scam P=0.287 R=0.120 F1=0.169; verdicts {'Safe': 6854, 'Suspicious': 31, 'Scam': 1504}; abstention {'abstained': 2202, 'coverage': 0.7375, 'model_accuracy_on_covered': 0.4728}

## Operating points (chosen on val)

```
{
  "model_threshold": 0.5088,
  "suspicious_score": 57,
  "scam_score": 58,
  "uncertain_band": {
    "low": 0.2088,
    "high": 0.8088
  }
}
```

## Category head (synthetic labels only)

- `synthetic_test`: accuracy 0.76, macro-F1 0.6481 (n=2346)
