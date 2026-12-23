# combined-buckets

Same as combined, but digits are mapped to number-length buckets (ml.preprocess.normalize_buckets) instead of 0.

Sizes: {'train': 10135, 'val': 2268, 'synthetic_test': 2346, 'uci_test': 774, 'all_scam_spam_short': 8389, 'n_features': 32000}

Threshold for each model chosen on the validation split; test metrics at that threshold.

## Test set `synthetic_test`

| model | P | R | F1 | ROC-AUC | PR-AUC | Brier | ECE | thr |
|---|---|---|---|---|---|---|---|---|
| majority | 0.000 | 0.000 | 0.000 | 0.5 | 0.5767 | 0.2743 | 0.1738 | 0.500 |
| rules_only | 0.991 | 0.853 | 0.917 | 0.9218 | 0.9352 | None | None | 0.100 |
| nb | 0.909 | 0.967 | 0.937 | 0.9905 | 0.9939 | 0.048 | 0.0462 | 0.015 |
| logreg_noweight | 0.952 | 0.993 | 0.972 | 0.9976 | 0.9983 | 0.0313 | 0.0844 | 0.321 |
| logreg_uncal | 0.950 | 0.993 | 0.971 | 0.9979 | 0.9985 | 0.0287 | 0.0818 | 0.345 |
| logreg_cal | 0.958 | 0.984 | 0.971 | 0.9956 | 0.9968 | 0.0319 | 0.0587 | 0.498 |
| linsvc_cal | 0.950 | 0.976 | 0.963 | 0.994 | 0.9957 | 0.0359 | 0.0714 | 0.541 |

Full system (logreg_cal + rules): flag≥Suspicious P=0.983 R=0.956 F1=0.969; flag=Scam P=0.989 R=0.953 F1=0.970; verdicts {'Safe': 1030, 'Suspicious': 12, 'Scam': 1304}; abstention {'abstained': 294, 'coverage': 0.8747, 'model_accuracy_on_covered': 0.9868}

## Test set `uci_test`

| model | P | R | F1 | ROC-AUC | PR-AUC | Brier | ECE | thr |
|---|---|---|---|---|---|---|---|---|
| majority | 0.000 | 0.000 | 0.000 | 0.5 | 0.124 | 0.1864 | 0.2789 | 0.500 |
| rules_only | 0.684 | 0.271 | 0.388 | 0.6228 | 0.2757 | None | None | 0.100 |
| nb | 0.891 | 0.938 | 0.914 | 0.9811 | 0.9573 | 0.0186 | 0.0219 | 0.015 |
| logreg_noweight | 1.000 | 0.958 | 0.979 | 0.9939 | 0.991 | 0.0068 | 0.0245 | 0.321 |
| logreg_uncal | 1.000 | 0.958 | 0.979 | 0.994 | 0.9909 | 0.0066 | 0.0267 | 0.345 |
| logreg_cal | 1.000 | 0.958 | 0.979 | 0.9936 | 0.9908 | 0.0049 | 0.0082 | 0.498 |
| linsvc_cal | 1.000 | 0.958 | 0.979 | 0.9949 | 0.9918 | 0.0035 | 0.0076 | 0.541 |

Full system (logreg_cal + rules): flag≥Suspicious P=0.989 R=0.938 F1=0.963; flag=Scam P=1.000 R=0.938 F1=0.968; verdicts {'Safe': 683, 'Suspicious': 1, 'Scam': 90}; abstention {'abstained': 10, 'coverage': 0.9871, 'model_accuracy_on_covered': 0.9974}

## Test set `all_scam_spam_short`

| model | P | R | F1 | ROC-AUC | PR-AUC | Brier | ECE | thr |
|---|---|---|---|---|---|---|---|---|
| majority | 0.000 | 0.000 | 0.000 | 0.5 | 0.4281 | 0.2455 | 0.0251 | 0.500 |
| rules_only | 0.393 | 0.076 | 0.127 | 0.495 | 0.4443 | None | None | 0.100 |
| nb | 0.353 | 0.256 | 0.297 | 0.4429 | 0.3937 | 0.4387 | 0.4283 | 0.015 |
| logreg_noweight | 0.380 | 0.268 | 0.314 | 0.4787 | 0.4067 | 0.3464 | 0.2975 | 0.321 |
| logreg_uncal | 0.385 | 0.288 | 0.329 | 0.4797 | 0.407 | 0.3439 | 0.2931 | 0.345 |
| logreg_cal | 0.337 | 0.187 | 0.241 | 0.4598 | 0.393 | 0.3963 | 0.3605 | 0.498 |
| linsvc_cal | 0.328 | 0.171 | 0.225 | 0.4616 | 0.39 | 0.4003 | 0.3667 | 0.541 |

Full system (logreg_cal + rules): flag≥Suspicious P=0.300 R=0.127 F1=0.178; flag=Scam P=0.295 R=0.122 F1=0.173; verdicts {'Safe': 6871, 'Suspicious': 33, 'Scam': 1485}; abstention {'abstained': 2197, 'coverage': 0.7381, 'model_accuracy_on_covered': 0.4761}

## Operating points (chosen on val)

```
{
  "model_threshold": 0.4976,
  "suspicious_score": 59,
  "scam_score": 60,
  "uncertain_band": {
    "low": 0.1976,
    "high": 0.7976
  }
}
```

## Category head (synthetic labels only)

- `synthetic_test`: accuracy 0.7818, macro-F1 0.6848 (n=2346)
