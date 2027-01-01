# lookalike-pairs

reported-plus-indic plus hand-written genuine look-alikes next to scams on the same subject (lookalike_pairs, synthetic), to lower false alarms on KYC, selection, recharge and parcel messages.

Sizes: {'train': 28765, 'val': 4490, 'synthetic_test': 2346, 'uci_test': 774, 'all_scam_spam_short': 8389, 'reported_sms_test': 1033, 'reported_email_test': 449, 'indic_ai_written': 1580, 'ushaar_test': 144, 'n_features': 32000}

Threshold for each model chosen on the validation split; test metrics at that threshold.

## Test set `synthetic_test`

| model | P | R | F1 | ROC-AUC | PR-AUC | Brier | ECE | thr |
|---|---|---|---|---|---|---|---|---|
| majority | 0.577 | 1.000 | 0.732 | 0.5 | 0.5767 | 0.25 | 0.0767 | 0.500 |
| rules_only | 0.945 | 0.859 | 0.900 | 0.922 | 0.9361 | None | None | 0.080 |
| nb | 0.969 | 0.965 | 0.967 | 0.9923 | 0.9951 | 0.0297 | 0.0321 | 0.305 |
| logreg_uncal | 0.937 | 0.976 | 0.956 | 0.9942 | 0.9958 | 0.0343 | 0.0462 | 0.467 |
| logreg_cal | 0.939 | 0.979 | 0.959 | 0.9944 | 0.996 | 0.0332 | 0.0535 | 0.357 |
| linsvc_cal | 0.920 | 0.990 | 0.954 | 0.9918 | 0.994 | 0.0412 | 0.056 | 0.328 |
| random_forest | 0.911 | 0.982 | 0.945 | 0.9803 | 0.9848 | 0.1028 | 0.1789 | 0.600 |
| grad_boost | 0.943 | 0.986 | 0.964 | 0.9959 | 0.997 | 0.045 | 0.0963 | 0.609 |

Full system (logreg_cal + rules): flag≥Suspicious P=0.957 R=0.966 F1=0.961; flag=Scam P=0.971 R=0.965 F1=0.968; verdicts {'Safe': 980, 'Suspicious': 22, 'Scam': 1344}; abstention {'abstained': 317, 'coverage': 0.8649, 'model_accuracy_on_covered': 0.9882}

## Test set `uci_test`

| model | P | R | F1 | ROC-AUC | PR-AUC | Brier | ECE | thr |
|---|---|---|---|---|---|---|---|---|
| majority | 0.124 | 1.000 | 0.221 | 0.5 | 0.124 | 0.25 | 0.376 | 0.500 |
| rules_only | 0.578 | 0.271 | 0.369 | 0.6228 | 0.2792 | None | None | 0.080 |
| nb | 0.875 | 0.948 | 0.910 | 0.9877 | 0.9677 | 0.0151 | 0.0166 | 0.305 |
| logreg_uncal | 0.868 | 0.958 | 0.911 | 0.997 | 0.9858 | 0.0166 | 0.0461 | 0.467 |
| logreg_cal | 0.910 | 0.948 | 0.929 | 0.9962 | 0.9837 | 0.0116 | 0.024 | 0.357 |
| linsvc_cal | 0.876 | 0.958 | 0.915 | 0.9967 | 0.9836 | 0.0121 | 0.024 | 0.328 |
| random_forest | 0.906 | 0.906 | 0.906 | 0.9943 | 0.9758 | 0.0402 | 0.1189 | 0.600 |
| grad_boost | 0.910 | 0.948 | 0.929 | 0.9941 | 0.976 | 0.0221 | 0.0552 | 0.609 |

Full system (logreg_cal + rules): flag≥Suspicious P=0.957 R=0.927 F1=0.942; flag=Scam P=0.967 R=0.927 F1=0.947; verdicts {'Safe': 681, 'Suspicious': 1, 'Scam': 92}; abstention {'abstained': 92, 'coverage': 0.8811, 'model_accuracy_on_covered': 0.9941}

## Test set `all_scam_spam_short`

| model | P | R | F1 | ROC-AUC | PR-AUC | Brier | ECE | thr |
|---|---|---|---|---|---|---|---|---|
| majority | 0.428 | 1.000 | 0.600 | 0.5 | 0.4281 | 0.25 | 0.0719 | 0.500 |
| rules_only | 0.398 | 0.078 | 0.130 | 0.4956 | 0.4445 | None | None | 0.080 |
| nb | 0.583 | 0.326 | 0.418 | 0.7123 | 0.5821 | 0.341 | 0.3128 | 0.305 |
| logreg_uncal | 0.618 | 0.425 | 0.504 | 0.7315 | 0.6747 | 0.2384 | 0.1976 | 0.467 |
| logreg_cal | 0.664 | 0.383 | 0.486 | 0.7419 | 0.6903 | 0.2594 | 0.2193 | 0.357 |
| linsvc_cal | 0.773 | 0.410 | 0.536 | 0.7584 | 0.7167 | 0.2537 | 0.2249 | 0.328 |
| random_forest | 0.630 | 0.271 | 0.379 | 0.6122 | 0.5407 | 0.2568 | 0.1286 | 0.600 |
| grad_boost | 0.721 | 0.341 | 0.463 | 0.6408 | 0.6239 | 0.2609 | 0.1972 | 0.609 |

Full system (logreg_cal + rules): flag≥Suspicious P=0.788 R=0.276 F1=0.409; flag=Scam P=0.798 R=0.256 F1=0.388; verdicts {'Safe': 7131, 'Suspicious': 107, 'Scam': 1151}; abstention {'abstained': 3366, 'coverage': 0.5988, 'model_accuracy_on_covered': 0.7529}

## Test set `reported_sms_test`

| model | P | R | F1 | ROC-AUC | PR-AUC | Brier | ECE | thr |
|---|---|---|---|---|---|---|---|---|
| majority | 0.911 | 1.000 | 0.953 | 0.5 | 0.9109 | 0.25 | 0.4109 | 0.500 |
| rules_only | 0.975 | 0.293 | 0.451 | 0.6125 | 0.9326 | None | None | 0.080 |
| nb | 0.982 | 0.888 | 0.933 | 0.9516 | 0.9948 | 0.1071 | 0.1204 | 0.305 |
| logreg_uncal | 0.987 | 0.945 | 0.965 | 0.9684 | 0.9964 | 0.0501 | 0.0764 | 0.467 |
| logreg_cal | 0.985 | 0.944 | 0.964 | 0.9683 | 0.9965 | 0.0649 | 0.103 | 0.357 |
| linsvc_cal | 0.983 | 0.959 | 0.970 | 0.9706 | 0.9968 | 0.0573 | 0.0899 | 0.328 |
| random_forest | 0.983 | 0.935 | 0.959 | 0.9522 | 0.9943 | 0.0546 | 0.1152 | 0.600 |
| grad_boost | 0.980 | 0.877 | 0.925 | 0.9303 | 0.9917 | 0.0726 | 0.1065 | 0.609 |

Full system (logreg_cal + rules): flag≥Suspicious P=0.987 R=0.910 F1=0.947; flag=Scam P=0.988 R=0.903 F1=0.944; verdicts {'Safe': 166, 'Suspicious': 7, 'Scam': 860}; abstention {'abstained': 134, 'coverage': 0.8703, 'model_accuracy_on_covered': 0.9789}

## Test set `reported_email_test`

| model | P | R | F1 | ROC-AUC | PR-AUC | Brier | ECE | thr |
|---|---|---|---|---|---|---|---|---|
| majority | 0.441 | 1.000 | 0.612 | 0.5 | 0.441 | 0.25 | 0.059 | 0.500 |
| rules_only | 0.777 | 0.439 | 0.561 | 0.6745 | 0.6137 | None | None | 0.080 |
| nb | 0.979 | 0.955 | 0.967 | 0.9954 | 0.9948 | 0.0254 | 0.0271 | 0.305 |
| logreg_uncal | 0.975 | 0.990 | 0.983 | 0.9984 | 0.998 | 0.0157 | 0.0322 | 0.467 |
| logreg_cal | 0.975 | 0.990 | 0.983 | 0.9983 | 0.9979 | 0.0142 | 0.022 | 0.357 |
| linsvc_cal | 0.985 | 0.990 | 0.987 | 0.9985 | 0.9982 | 0.0129 | 0.025 | 0.328 |
| random_forest | 0.965 | 0.980 | 0.972 | 0.9954 | 0.9957 | 0.0514 | 0.1407 | 0.600 |
| grad_boost | 0.950 | 0.965 | 0.957 | 0.9936 | 0.993 | 0.0323 | 0.0349 | 0.609 |

Full system (logreg_cal + rules): flag≥Suspicious P=0.990 R=0.985 F1=0.987; flag=Scam P=0.990 R=0.985 F1=0.987; verdicts {'Safe': 252, 'Suspicious': 0, 'Scam': 197}; abstention {'abstained': 32, 'coverage': 0.9287, 'model_accuracy_on_covered': 0.9904}

## Test set `indic_ai_written`

| model | P | R | F1 | ROC-AUC | PR-AUC | Brier | ECE | thr |
|---|---|---|---|---|---|---|---|---|
| majority | 0.504 | 1.000 | 0.671 | 0.5 | 0.5044 | 0.25 | 0.0044 | 0.500 |
| rules_only | 0.861 | 0.720 | 0.784 | 0.8233 | 0.8149 | None | None | 0.080 |
| nb | 0.724 | 0.960 | 0.825 | 0.9376 | 0.9381 | 0.1526 | 0.1576 | 0.305 |
| logreg_uncal | 0.750 | 0.930 | 0.830 | 0.9169 | 0.9233 | 0.1383 | 0.1202 | 0.467 |
| logreg_cal | 0.762 | 0.921 | 0.834 | 0.917 | 0.922 | 0.1215 | 0.076 | 0.357 |
| linsvc_cal | 0.750 | 0.917 | 0.826 | 0.9067 | 0.9106 | 0.1267 | 0.0712 | 0.328 |
| random_forest | 0.743 | 0.839 | 0.788 | 0.8723 | 0.8715 | 0.1717 | 0.1396 | 0.600 |
| grad_boost | 0.767 | 0.911 | 0.833 | 0.9039 | 0.9013 | 0.1514 | 0.132 | 0.609 |

Full system (logreg_cal + rules): flag≥Suspicious P=0.806 R=0.918 F1=0.859; flag=Scam P=0.812 R=0.907 F1=0.857; verdicts {'Safe': 672, 'Suspicious': 18, 'Scam': 890}; abstention {'abstained': 366, 'coverage': 0.7684, 'model_accuracy_on_covered': 0.8542}

## Test set `ushaar_test`

| model | P | R | F1 | ROC-AUC | PR-AUC | Brier | ECE | thr |
|---|---|---|---|---|---|---|---|---|
| majority | 0.465 | 1.000 | 0.635 | 0.5 | 0.4653 | 0.25 | 0.0347 | 0.500 |
| rules_only | 0.676 | 0.716 | 0.696 | 0.7836 | 0.7913 | None | None | 0.080 |
| nb | 0.691 | 1.000 | 0.817 | 0.9589 | 0.956 | 0.1547 | 0.1728 | 0.305 |
| logreg_uncal | 0.787 | 0.940 | 0.857 | 0.9591 | 0.9601 | 0.0951 | 0.0956 | 0.467 |
| logreg_cal | 0.797 | 0.940 | 0.863 | 0.963 | 0.9658 | 0.0742 | 0.0827 | 0.357 |
| linsvc_cal | 0.818 | 0.940 | 0.875 | 0.9719 | 0.9725 | 0.0678 | 0.0733 | 0.328 |
| random_forest | 0.838 | 0.925 | 0.879 | 0.9686 | 0.9705 | 0.1136 | 0.2039 | 0.600 |
| grad_boost | 0.895 | 0.895 | 0.895 | 0.9453 | 0.9353 | 0.0876 | 0.0855 | 0.609 |

Full system (logreg_cal + rules): flag≥Suspicious P=0.829 R=0.940 F1=0.881; flag=Scam P=0.851 R=0.940 F1=0.894; verdicts {'Safe': 68, 'Suspicious': 2, 'Scam': 74}; abstention {'abstained': 28, 'coverage': 0.8056, 'model_accuracy_on_covered': 0.9138}

## Operating points (chosen on val)

```
{
  "model_threshold": 0.3573,
  "suspicious_score": 46,
  "scam_score": 49,
  "uncertain_band": {
    "low": 0.0573,
    "high": 0.6573
  }
}
```

## Category head (synthetic labels only)

- `synthetic_test`: accuracy 0.7907, macro-F1 0.6959 (n=2346)
