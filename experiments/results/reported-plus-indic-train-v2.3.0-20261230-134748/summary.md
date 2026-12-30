# reported-plus-indic

reported-sms-email plus AI-written Indian messages by another author (ushaar_ai_written), to teach the model what genuine bank, tax and courier messages look like.

Sizes: {'train': 27036, 'val': 4317, 'synthetic_test': 2346, 'uci_test': 774, 'all_scam_spam_short': 8389, 'reported_sms_test': 1033, 'reported_email_test': 449, 'indic_ai_written': 1580, 'ushaar_test': 144, 'n_features': 32000}

Threshold for each model chosen on the validation split; test metrics at that threshold.

## Test set `synthetic_test`

| model | P | R | F1 | ROC-AUC | PR-AUC | Brier | ECE | thr |
|---|---|---|---|---|---|---|---|---|
| majority | 0.577 | 1.000 | 0.732 | 0.5 | 0.5767 | 0.25 | 0.0767 | 0.500 |
| rules_only | 0.945 | 0.859 | 0.900 | 0.922 | 0.9361 | None | None | 0.080 |
| nb | 0.940 | 0.963 | 0.951 | 0.9906 | 0.9941 | 0.035 | 0.0402 | 0.349 |
| logreg_uncal | 0.951 | 0.984 | 0.967 | 0.9969 | 0.9978 | 0.0272 | 0.0521 | 0.456 |
| logreg_cal | 0.934 | 0.980 | 0.956 | 0.9934 | 0.9952 | 0.0367 | 0.0512 | 0.352 |
| linsvc_cal | 0.917 | 0.995 | 0.954 | 0.9918 | 0.9939 | 0.0407 | 0.0565 | 0.344 |
| random_forest | 0.801 | 0.990 | 0.886 | 0.9631 | 0.974 | 0.1134 | 0.1695 | 0.535 |
| grad_boost | 0.935 | 0.985 | 0.959 | 0.9901 | 0.9927 | 0.0541 | 0.081 | 0.576 |

Full system (logreg_cal + rules): flag≥Suspicious P=0.951 R=0.966 F1=0.959; flag=Scam P=0.955 R=0.965 F1=0.960; verdicts {'Safe': 972, 'Suspicious': 6, 'Scam': 1368}; abstention {'abstained': 124, 'coverage': 0.9471, 'model_accuracy_on_covered': 0.9676}

## Test set `uci_test`

| model | P | R | F1 | ROC-AUC | PR-AUC | Brier | ECE | thr |
|---|---|---|---|---|---|---|---|---|
| majority | 0.124 | 1.000 | 0.221 | 0.5 | 0.124 | 0.25 | 0.376 | 0.500 |
| rules_only | 0.578 | 0.271 | 0.369 | 0.6228 | 0.2792 | None | None | 0.080 |
| nb | 0.876 | 0.958 | 0.915 | 0.9881 | 0.9659 | 0.0159 | 0.0191 | 0.349 |
| logreg_uncal | 0.844 | 0.958 | 0.898 | 0.9969 | 0.9838 | 0.0195 | 0.0526 | 0.456 |
| logreg_cal | 0.901 | 0.948 | 0.924 | 0.9971 | 0.9853 | 0.0122 | 0.0272 | 0.352 |
| linsvc_cal | 0.851 | 0.948 | 0.897 | 0.9971 | 0.9842 | 0.0131 | 0.0237 | 0.344 |
| random_forest | 0.814 | 0.958 | 0.880 | 0.9961 | 0.9789 | 0.0395 | 0.121 | 0.535 |
| grad_boost | 0.865 | 0.938 | 0.900 | 0.9923 | 0.9715 | 0.0259 | 0.0574 | 0.576 |

Full system (logreg_cal + rules): flag≥Suspicious P=0.947 R=0.938 F1=0.942; flag=Scam P=0.947 R=0.938 F1=0.942; verdicts {'Safe': 679, 'Suspicious': 0, 'Scam': 95}; abstention {'abstained': 24, 'coverage': 0.969, 'model_accuracy_on_covered': 0.9893}

## Test set `all_scam_spam_short`

| model | P | R | F1 | ROC-AUC | PR-AUC | Brier | ECE | thr |
|---|---|---|---|---|---|---|---|---|
| majority | 0.428 | 1.000 | 0.600 | 0.5 | 0.4281 | 0.25 | 0.0719 | 0.500 |
| rules_only | 0.394 | 0.076 | 0.128 | 0.495 | 0.4441 | None | None | 0.080 |
| nb | 0.580 | 0.312 | 0.406 | 0.7145 | 0.586 | 0.3403 | 0.3159 | 0.349 |
| logreg_uncal | 0.761 | 0.439 | 0.557 | 0.7551 | 0.7107 | 0.2211 | 0.1465 | 0.456 |
| logreg_cal | 0.778 | 0.384 | 0.514 | 0.7424 | 0.6936 | 0.2569 | 0.2166 | 0.352 |
| linsvc_cal | 0.774 | 0.404 | 0.531 | 0.7575 | 0.7181 | 0.2511 | 0.2213 | 0.344 |
| random_forest | 0.629 | 0.360 | 0.458 | 0.609 | 0.5341 | 0.2579 | 0.1315 | 0.535 |
| grad_boost | 0.688 | 0.371 | 0.482 | 0.6413 | 0.6184 | 0.2552 | 0.1577 | 0.576 |

Full system (logreg_cal + rules): flag≥Suspicious P=0.776 R=0.281 F1=0.413; flag=Scam P=0.780 R=0.274 F1=0.406; verdicts {'Safe': 7087, 'Suspicious': 39, 'Scam': 1263}; abstention {'abstained': 1669, 'coverage': 0.801, 'model_accuracy_on_covered': 0.7025}

## Test set `reported_sms_test`

| model | P | R | F1 | ROC-AUC | PR-AUC | Brier | ECE | thr |
|---|---|---|---|---|---|---|---|---|
| majority | 0.911 | 1.000 | 0.953 | 0.5 | 0.9109 | 0.25 | 0.4109 | 0.500 |
| rules_only | 0.975 | 0.293 | 0.451 | 0.6125 | 0.9326 | None | None | 0.080 |
| nb | 0.984 | 0.893 | 0.936 | 0.9541 | 0.9951 | 0.1008 | 0.1124 | 0.349 |
| logreg_uncal | 0.985 | 0.953 | 0.969 | 0.9689 | 0.9966 | 0.0469 | 0.0715 | 0.456 |
| logreg_cal | 0.985 | 0.948 | 0.966 | 0.966 | 0.9962 | 0.0632 | 0.0985 | 0.352 |
| linsvc_cal | 0.984 | 0.961 | 0.972 | 0.9698 | 0.9967 | 0.0558 | 0.0874 | 0.344 |
| random_forest | 0.976 | 0.959 | 0.967 | 0.9497 | 0.9938 | 0.0527 | 0.1119 | 0.535 |
| grad_boost | 0.979 | 0.889 | 0.932 | 0.93 | 0.9917 | 0.0719 | 0.0966 | 0.576 |

Full system (logreg_cal + rules): flag≥Suspicious P=0.986 R=0.915 F1=0.949; flag=Scam P=0.986 R=0.914 F1=0.949; verdicts {'Safe': 160, 'Suspicious': 1, 'Scam': 872}; abstention {'abstained': 59, 'coverage': 0.9429, 'model_accuracy_on_covered': 0.96}

## Test set `reported_email_test`

| model | P | R | F1 | ROC-AUC | PR-AUC | Brier | ECE | thr |
|---|---|---|---|---|---|---|---|---|
| majority | 0.441 | 1.000 | 0.612 | 0.5 | 0.441 | 0.25 | 0.059 | 0.500 |
| rules_only | 0.777 | 0.439 | 0.561 | 0.6745 | 0.6137 | None | None | 0.080 |
| nb | 0.979 | 0.955 | 0.967 | 0.9954 | 0.9949 | 0.0247 | 0.0259 | 0.349 |
| logreg_uncal | 0.980 | 0.990 | 0.985 | 0.9985 | 0.9981 | 0.0151 | 0.0348 | 0.456 |
| logreg_cal | 0.975 | 0.990 | 0.983 | 0.9983 | 0.998 | 0.0141 | 0.0282 | 0.352 |
| linsvc_cal | 0.985 | 0.990 | 0.987 | 0.9986 | 0.9983 | 0.0124 | 0.0249 | 0.344 |
| random_forest | 0.929 | 0.990 | 0.958 | 0.9948 | 0.9946 | 0.0511 | 0.1434 | 0.535 |
| grad_boost | 0.951 | 0.970 | 0.960 | 0.9934 | 0.9938 | 0.0294 | 0.0383 | 0.576 |

Full system (logreg_cal + rules): flag≥Suspicious P=0.985 R=0.990 F1=0.987; flag=Scam P=0.990 R=0.990 F1=0.990; verdicts {'Safe': 250, 'Suspicious': 1, 'Scam': 198}; abstention {'abstained': 9, 'coverage': 0.98, 'model_accuracy_on_covered': 0.9886}

## Test set `indic_ai_written`

| model | P | R | F1 | ROC-AUC | PR-AUC | Brier | ECE | thr |
|---|---|---|---|---|---|---|---|---|
| majority | 0.504 | 1.000 | 0.671 | 0.5 | 0.5044 | 0.25 | 0.0044 | 0.500 |
| rules_only | 0.866 | 0.704 | 0.776 | 0.8183 | 0.8151 | None | None | 0.080 |
| nb | 0.721 | 0.960 | 0.824 | 0.9237 | 0.9216 | 0.1688 | 0.1717 | 0.349 |
| logreg_uncal | 0.740 | 0.926 | 0.823 | 0.9009 | 0.9043 | 0.146 | 0.1142 | 0.456 |
| logreg_cal | 0.747 | 0.918 | 0.824 | 0.9006 | 0.9018 | 0.1351 | 0.0862 | 0.352 |
| linsvc_cal | 0.745 | 0.908 | 0.819 | 0.8938 | 0.8944 | 0.1367 | 0.0755 | 0.344 |
| random_forest | 0.672 | 0.900 | 0.769 | 0.8326 | 0.8242 | 0.1864 | 0.1229 | 0.535 |
| grad_boost | 0.747 | 0.883 | 0.810 | 0.874 | 0.8686 | 0.1636 | 0.1177 | 0.576 |

Full system (logreg_cal + rules): flag≥Suspicious P=0.782 R=0.901 F1=0.837; flag=Scam P=0.786 R=0.898 F1=0.838; verdicts {'Safe': 662, 'Suspicious': 7, 'Scam': 911}; abstention {'abstained': 153, 'coverage': 0.9032, 'model_accuracy_on_covered': 0.8206}

## Test set `ushaar_test`

| model | P | R | F1 | ROC-AUC | PR-AUC | Brier | ECE | thr |
|---|---|---|---|---|---|---|---|---|
| majority | 0.465 | 1.000 | 0.635 | 0.5 | 0.4653 | 0.25 | 0.0347 | 0.500 |
| rules_only | 0.676 | 0.716 | 0.696 | 0.7836 | 0.7913 | None | None | 0.080 |
| nb | 0.673 | 0.985 | 0.800 | 0.9575 | 0.9536 | 0.1623 | 0.1843 | 0.349 |
| logreg_uncal | 0.808 | 0.940 | 0.869 | 0.9653 | 0.9669 | 0.0857 | 0.0884 | 0.456 |
| logreg_cal | 0.808 | 0.940 | 0.869 | 0.963 | 0.9639 | 0.0757 | 0.0834 | 0.352 |
| linsvc_cal | 0.818 | 0.940 | 0.875 | 0.974 | 0.9731 | 0.0654 | 0.0637 | 0.344 |
| random_forest | 0.812 | 0.970 | 0.884 | 0.963 | 0.963 | 0.1201 | 0.2065 | 0.535 |
| grad_boost | 0.838 | 0.925 | 0.879 | 0.925 | 0.9009 | 0.1071 | 0.1197 | 0.576 |

Full system (logreg_cal + rules): flag≥Suspicious P=0.818 R=0.940 F1=0.875; flag=Scam P=0.816 R=0.925 F1=0.867; verdicts {'Safe': 67, 'Suspicious': 1, 'Scam': 76}; abstention {'abstained': 8, 'coverage': 0.9444, 'model_accuracy_on_covered': 0.875}

## Operating points (chosen on val)

```
{
  "model_threshold": 0.3524,
  "suspicious_score": 45,
  "scam_score": 46,
  "uncertain_band": {
    "low": 0.2024,
    "high": 0.5024
  }
}
```

## Category head (synthetic labels only)

- `synthetic_test`: accuracy 0.7643, macro-F1 0.6729 (n=2346)
