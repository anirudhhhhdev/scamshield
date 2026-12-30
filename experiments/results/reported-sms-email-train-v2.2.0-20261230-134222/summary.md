# reported-sms-email

reported-sms plus real phishing and office e-mails (reported_email).

Sizes: {'train': 21955, 'val': 3754, 'synthetic_test': 2346, 'uci_test': 774, 'all_scam_spam_short': 8389, 'reported_sms_test': 1033, 'reported_email_test': 449, 'indic_ai_written': 1580, 'n_features': 32000}

Threshold for each model chosen on the validation split; test metrics at that threshold.

## Test set `synthetic_test`

| model | P | R | F1 | ROC-AUC | PR-AUC | Brier | ECE | thr |
|---|---|---|---|---|---|---|---|---|
| majority | 0.577 | 1.000 | 0.732 | 0.5 | 0.5767 | 0.25 | 0.0767 | 0.500 |
| rules_only | 0.577 | 1.000 | 0.732 | 0.922 | 0.9361 | None | None | 0.000 |
| nb | 0.839 | 0.967 | 0.898 | 0.9758 | 0.985 | 0.0994 | 0.1122 | 0.372 |
| logreg_noweight | 0.912 | 0.962 | 0.936 | 0.9859 | 0.9908 | 0.0491 | 0.0532 | 0.426 |
| logreg_uncal | 0.912 | 0.962 | 0.936 | 0.9859 | 0.9908 | 0.0491 | 0.0532 | 0.426 |
| logreg_cal | 0.859 | 0.961 | 0.907 | 0.976 | 0.9856 | 0.0624 | 0.0821 | 0.275 |
| linsvc_cal | 0.858 | 0.949 | 0.901 | 0.9639 | 0.9765 | 0.0795 | 0.07 | 0.341 |
| random_forest | 0.750 | 0.997 | 0.856 | 0.9435 | 0.958 | 0.1472 | 0.1744 | 0.580 |
| grad_boost | 0.847 | 0.974 | 0.906 | 0.9815 | 0.9878 | 0.0997 | 0.1374 | 0.627 |

Full system (logreg_cal + rules): flag≥Suspicious P=0.932 R=0.966 F1=0.949; flag=Scam P=0.989 R=0.936 F1=0.962; verdicts {'Safe': 944, 'Suspicious': 121, 'Scam': 1281}; abstention {'abstained': 940, 'coverage': 0.5993, 'model_accuracy_on_covered': 0.963}

## Test set `uci_test`

| model | P | R | F1 | ROC-AUC | PR-AUC | Brier | ECE | thr |
|---|---|---|---|---|---|---|---|---|
| majority | 0.124 | 1.000 | 0.221 | 0.5 | 0.124 | 0.25 | 0.376 | 0.500 |
| rules_only | 0.124 | 1.000 | 0.221 | 0.6228 | 0.2792 | None | None | 0.000 |
| nb | 0.902 | 0.958 | 0.929 | 0.988 | 0.9682 | 0.0153 | 0.0196 | 0.372 |
| logreg_noweight | 0.839 | 0.979 | 0.904 | 0.9969 | 0.9856 | 0.0203 | 0.0549 | 0.426 |
| logreg_uncal | 0.839 | 0.979 | 0.904 | 0.9969 | 0.9856 | 0.0203 | 0.0549 | 0.426 |
| logreg_cal | 0.847 | 0.979 | 0.908 | 0.9964 | 0.9864 | 0.0123 | 0.0353 | 0.275 |
| linsvc_cal | 0.893 | 0.958 | 0.925 | 0.9972 | 0.9858 | 0.0125 | 0.0312 | 0.341 |
| random_forest | 0.846 | 0.969 | 0.903 | 0.9963 | 0.9801 | 0.0421 | 0.1231 | 0.580 |
| grad_boost | 0.829 | 0.958 | 0.889 | 0.9918 | 0.9703 | 0.0288 | 0.0547 | 0.627 |

Full system (logreg_cal + rules): flag≥Suspicious P=0.929 R=0.958 F1=0.944; flag=Scam P=0.978 R=0.906 F1=0.941; verdicts {'Safe': 675, 'Suspicious': 10, 'Scam': 89}; abstention {'abstained': 662, 'coverage': 0.1447, 'model_accuracy_on_covered': 0.9821}

## Test set `all_scam_spam_short`

| model | P | R | F1 | ROC-AUC | PR-AUC | Brier | ECE | thr |
|---|---|---|---|---|---|---|---|---|
| majority | 0.428 | 1.000 | 0.600 | 0.5 | 0.4281 | 0.25 | 0.0719 | 0.500 |
| rules_only | 0.428 | 1.000 | 0.600 | 0.495 | 0.4441 | None | None | 0.000 |
| nb | 0.603 | 0.361 | 0.452 | 0.7336 | 0.6108 | 0.324 | 0.3023 | 0.372 |
| logreg_noweight | 0.762 | 0.468 | 0.580 | 0.7661 | 0.7212 | 0.2163 | 0.1428 | 0.426 |
| logreg_uncal | 0.762 | 0.468 | 0.580 | 0.7661 | 0.7212 | 0.2163 | 0.1428 | 0.426 |
| logreg_cal | 0.716 | 0.449 | 0.552 | 0.7535 | 0.7047 | 0.2513 | 0.2189 | 0.275 |
| linsvc_cal | 0.776 | 0.351 | 0.484 | 0.7782 | 0.7339 | 0.2549 | 0.2425 | 0.341 |
| random_forest | 0.628 | 0.407 | 0.493 | 0.6088 | 0.5488 | 0.2597 | 0.135 | 0.580 |
| grad_boost | 0.531 | 0.409 | 0.462 | 0.6163 | 0.5823 | 0.3009 | 0.2644 | 0.627 |

Full system (logreg_cal + rules): flag≥Suspicious P=0.782 R=0.273 F1=0.405; flag=Scam P=0.861 R=0.152 F1=0.259; verdicts {'Safe': 7136, 'Suspicious': 618, 'Scam': 635}; abstention {'abstained': 7062, 'coverage': 0.1582, 'model_accuracy_on_covered': 0.6933}

## Test set `reported_sms_test`

| model | P | R | F1 | ROC-AUC | PR-AUC | Brier | ECE | thr |
|---|---|---|---|---|---|---|---|---|
| majority | 0.911 | 1.000 | 0.953 | 0.5 | 0.9109 | 0.25 | 0.4109 | 0.500 |
| rules_only | 0.911 | 1.000 | 0.953 | 0.6125 | 0.9326 | None | None | 0.000 |
| nb | 0.981 | 0.922 | 0.951 | 0.9551 | 0.9952 | 0.0772 | 0.0868 | 0.372 |
| logreg_noweight | 0.982 | 0.967 | 0.974 | 0.9665 | 0.996 | 0.0405 | 0.0585 | 0.426 |
| logreg_uncal | 0.982 | 0.967 | 0.974 | 0.9665 | 0.996 | 0.0405 | 0.0585 | 0.426 |
| logreg_cal | 0.982 | 0.964 | 0.973 | 0.9647 | 0.9958 | 0.0664 | 0.1191 | 0.275 |
| linsvc_cal | 0.983 | 0.961 | 0.972 | 0.9649 | 0.9958 | 0.0575 | 0.1052 | 0.341 |
| random_forest | 0.975 | 0.965 | 0.970 | 0.9431 | 0.9928 | 0.0439 | 0.0828 | 0.580 |
| grad_boost | 0.976 | 0.924 | 0.950 | 0.9446 | 0.9939 | 0.0525 | 0.0554 | 0.627 |

Full system (logreg_cal + rules): flag≥Suspicious P=0.988 R=0.924 F1=0.955; flag=Scam P=0.991 R=0.851 F1=0.916; verdicts {'Safe': 152, 'Suspicious': 73, 'Scam': 808}; abstention {'abstained': 180, 'coverage': 0.8258, 'model_accuracy_on_covered': 0.9894}

## Test set `reported_email_test`

| model | P | R | F1 | ROC-AUC | PR-AUC | Brier | ECE | thr |
|---|---|---|---|---|---|---|---|---|
| majority | 0.441 | 1.000 | 0.612 | 0.5 | 0.441 | 0.25 | 0.059 | 0.500 |
| rules_only | 0.441 | 1.000 | 0.612 | 0.6745 | 0.6137 | None | None | 0.000 |
| nb | 0.975 | 0.965 | 0.970 | 0.9959 | 0.9954 | 0.0217 | 0.0258 | 0.372 |
| logreg_noweight | 0.970 | 0.995 | 0.983 | 0.9987 | 0.9985 | 0.0134 | 0.0363 | 0.426 |
| logreg_uncal | 0.970 | 0.995 | 0.983 | 0.9987 | 0.9985 | 0.0134 | 0.0363 | 0.426 |
| logreg_cal | 0.970 | 0.990 | 0.980 | 0.9986 | 0.9983 | 0.0142 | 0.0372 | 0.275 |
| linsvc_cal | 0.995 | 0.990 | 0.992 | 0.9988 | 0.9987 | 0.0126 | 0.0349 | 0.341 |
| random_forest | 0.942 | 0.990 | 0.966 | 0.9962 | 0.996 | 0.0523 | 0.1347 | 0.580 |
| grad_boost | 0.960 | 0.965 | 0.962 | 0.9936 | 0.9919 | 0.0298 | 0.0277 | 0.627 |

Full system (logreg_cal + rules): flag≥Suspicious P=0.995 R=0.990 F1=0.992; flag=Scam P=0.995 R=0.939 F1=0.966; verdicts {'Safe': 252, 'Suspicious': 10, 'Scam': 187}; abstention {'abstained': 228, 'coverage': 0.4922, 'model_accuracy_on_covered': 0.9864}

## Test set `indic_ai_written`

| model | P | R | F1 | ROC-AUC | PR-AUC | Brier | ECE | thr |
|---|---|---|---|---|---|---|---|---|
| majority | 0.504 | 1.000 | 0.671 | 0.5 | 0.5044 | 0.25 | 0.0044 | 0.500 |
| rules_only | 0.504 | 1.000 | 0.671 | 0.8183 | 0.8151 | None | None | 0.000 |
| nb | 0.628 | 0.974 | 0.763 | 0.8819 | 0.8775 | 0.2602 | 0.2715 | 0.372 |
| logreg_noweight | 0.617 | 0.956 | 0.750 | 0.8242 | 0.8062 | 0.2408 | 0.2384 | 0.426 |
| logreg_uncal | 0.617 | 0.956 | 0.750 | 0.8242 | 0.8062 | 0.2408 | 0.2384 | 0.426 |
| logreg_cal | 0.605 | 0.967 | 0.744 | 0.8217 | 0.8009 | 0.2031 | 0.1633 | 0.275 |
| linsvc_cal | 0.608 | 0.944 | 0.740 | 0.7834 | 0.754 | 0.2182 | 0.1575 | 0.341 |
| random_forest | 0.575 | 0.957 | 0.719 | 0.752 | 0.7229 | 0.2687 | 0.2518 | 0.580 |
| grad_boost | 0.624 | 0.940 | 0.750 | 0.8113 | 0.7871 | 0.2669 | 0.2692 | 0.627 |

Full system (logreg_cal + rules): flag≥Suspicious P=0.650 R=0.941 F1=0.769; flag=Scam P=0.706 R=0.868 F1=0.779; verdicts {'Safe': 427, 'Suspicious': 173, 'Scam': 980}; abstention {'abstained': 458, 'coverage': 0.7101, 'model_accuracy_on_covered': 0.68}

## Operating points (chosen on val)

```
{
  "model_threshold": 0.2747,
  "suspicious_score": 42,
  "scam_score": 60,
  "uncertain_band": {
    "low": 0.0,
    "high": 0.5747
  }
}
```

## Category head (synthetic labels only)

- `synthetic_test`: accuracy 0.7617, macro-F1 0.6713 (n=2346)
