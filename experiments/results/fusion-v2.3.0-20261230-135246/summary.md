# Fusion comparison, model 2.3.0

Choice: **learned** (learned only if val OOF log-loss <= and PR-AUC >= noisy-OR)

## Validation (combiner: 5-fold out-of-fold)

| fusion | log-loss | Brier | PR-AUC | ROC-AUC |
|---|---|---|---|---|
| noisy_or | 0.1646 | 0.0405 | 0.9898 | 0.9892 |
| learned_oof | 0.1236 | 0.0337 | 0.9903 | 0.9899 |

Operating points chosen on val: {"noisy_or": {"suspicious_score": 65, "scam_score": 75, "uncertain_score": 41}, "learned": {"suspicious_score": 64, "scam_score": 81, "uncertain_score": 37}}

## Test sets

| set | fusion | log-loss | PR-AUC | flag>=Suspicious P / R / F1 | flag=Scam P / R / F1 | verdicts |
|---|---|---|---|---|---|---|
| synthetic_test | noisy_or | 0.1485 | 0.9973 | 0.990 / 0.948 / 0.968 | 1.000 / 0.890 / 0.942 | {'Safe': 1051, 'Suspicious': 91, 'Scam': 1204} |
| synthetic_test | learned | 0.0873 | 0.9975 | 0.989 / 0.966 / 0.977 | 1.000 / 0.902 / 0.948 | {'Safe': 1024, 'Suspicious': 102, 'Scam': 1220} |
| uci_test | noisy_or | 0.0635 | 0.9849 | 0.989 / 0.906 / 0.946 | 1.000 / 0.885 / 0.939 | {'Safe': 686, 'Suspicious': 3, 'Scam': 85} |
| uci_test | learned | 0.0442 | 0.9858 | 0.978 / 0.906 / 0.941 | 0.988 / 0.885 / 0.934 | {'Safe': 685, 'Suspicious': 3, 'Scam': 86} |
| all_scam_spam_short | noisy_or | 0.8612 | 0.6855 | 0.840 / 0.159 / 0.268 | 0.874 / 0.104 / 0.186 | {'Safe': 7708, 'Suspicious': 253, 'Scam': 428} |
| all_scam_spam_short | learned | 1.0004 | 0.6582 | 0.740 / 0.179 / 0.288 | 0.772 / 0.112 / 0.196 | {'Safe': 7520, 'Suspicious': 347, 'Scam': 522} |
| reported_sms_test | noisy_or | 0.2918 | 0.9962 | 0.990 / 0.847 / 0.913 | 0.996 / 0.796 / 0.885 | {'Safe': 228, 'Suspicious': 53, 'Scam': 752} |
| reported_sms_test | learned | 0.239 | 0.9963 | 0.990 / 0.858 / 0.919 | 0.996 / 0.798 / 0.886 | {'Safe': 218, 'Suspicious': 61, 'Scam': 754} |
| reported_email_test | noisy_or | 0.1002 | 0.9979 | 0.995 / 0.944 / 0.969 | 0.995 / 0.924 / 0.958 | {'Safe': 261, 'Suspicious': 4, 'Scam': 184} |
| reported_email_test | learned | 0.0504 | 0.9982 | 0.990 / 0.960 / 0.974 | 0.995 / 0.944 / 0.969 | {'Safe': 257, 'Suspicious': 4, 'Scam': 188} |
| indic_ai_written | noisy_or | 0.3966 | 0.9217 | 0.842 / 0.831 / 0.836 | 0.871 / 0.754 / 0.808 | {'Safe': 794, 'Suspicious': 96, 'Scam': 690} |
| indic_ai_written | learned | 0.4604 | 0.9232 | 0.828 / 0.876 / 0.851 | 0.867 / 0.809 / 0.837 | {'Safe': 737, 'Suspicious': 99, 'Scam': 744} |
| ushaar_test | noisy_or | 0.2724 | 0.9649 | 0.952 / 0.895 / 0.923 | 0.964 / 0.791 / 0.869 | {'Safe': 81, 'Suspicious': 8, 'Scam': 55} |
| ushaar_test | learned | 0.2702 | 0.9629 | 0.882 / 0.895 / 0.889 | 0.967 / 0.866 / 0.913 | {'Safe': 76, 'Suspicious': 8, 'Scam': 60} |

## Hand-written regression set, dev split (not real data)

| fusion | dev |
|---|---|
| noisy_or | 33/35 |
| learned | 33/35 |

## Learned weights

```
{
  "type": "learned",
  "intercept": -0.35416,
  "model_logit_weight": 1.09591,
  "rule_weights": {
    "urgency": 1.88052,
    "asks_secret": 1.73578,
    "upi_collect": 0.09056,
    "impersonation": 1.23105,
    "app_install": 0.27352,
    "threat": 0.0,
    "extortion": 0.0462,
    "money_lure": 1.42429,
    "fee_first": 1.52773,
    "risky_link": 1.26628,
    "personal_upi": 2.13581,
    "format_anomaly": 0.34837
  },
  "residual_rules": [
    "risky_email",
    "non_official_sender",
    "prize_hype"
  ],
  "C": 1.0,
  "fitted_on": "val",
  "min_hits": 20
}
```
