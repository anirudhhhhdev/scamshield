# Fusion comparison, model 2.3.0

Choice: **learned** (learned only if val OOF log-loss <= and PR-AUC >= noisy-OR)

## Validation (combiner: 5-fold out-of-fold)

| fusion | log-loss | Brier | PR-AUC | ROC-AUC |
|---|---|---|---|---|
| noisy_or | 0.1646 | 0.0405 | 0.9898 | 0.9892 |
| learned_oof | 0.1236 | 0.0337 | 0.9903 | 0.9899 |

Operating points chosen on val: {"noisy_or": {"suspicious_score": 42, "scam_score": 87, "uncertain_score": 42}, "learned": {"suspicious_score": 42, "scam_score": 98, "uncertain_score": 42}}

## Test sets

| set | fusion | log-loss | PR-AUC | flag>=Suspicious P / R / F1 | flag=Scam P / R / F1 | verdicts |
|---|---|---|---|---|---|---|
| synthetic_test | noisy_or | 0.1485 | 0.9973 | 0.945 / 0.968 / 0.956 | 1.000 / 0.664 / 0.798 | {'Safe': 961, 'Suspicious': 487, 'Scam': 898} |
| synthetic_test | learned | 0.0873 | 0.9975 | 0.951 / 0.967 / 0.959 | 1.000 / 0.724 / 0.840 | {'Safe': 971, 'Suspicious': 396, 'Scam': 979} |
| uci_test | noisy_or | 0.0635 | 0.9849 | 0.948 / 0.948 / 0.948 | 1.000 / 0.802 / 0.890 | {'Safe': 678, 'Suspicious': 19, 'Scam': 77} |
| uci_test | learned | 0.0442 | 0.9858 | 0.947 / 0.938 / 0.942 | 1.000 / 0.760 / 0.864 | {'Safe': 679, 'Suspicious': 22, 'Scam': 73} |
| all_scam_spam_short | noisy_or | 0.8612 | 0.6855 | 0.772 / 0.305 / 0.437 | 0.984 / 0.033 / 0.064 | {'Safe': 6972, 'Suspicious': 1296, 'Scam': 121} |
| all_scam_spam_short | learned | 1.0004 | 0.6582 | 0.735 / 0.275 / 0.401 | 0.971 / 0.028 / 0.055 | {'Safe': 7043, 'Suspicious': 1242, 'Scam': 104} |
| reported_sms_test | noisy_or | 0.2918 | 0.9962 | 0.986 / 0.920 / 0.952 | 0.998 / 0.603 / 0.751 | {'Safe': 155, 'Suspicious': 310, 'Scam': 568} |
| reported_sms_test | learned | 0.239 | 0.9963 | 0.986 / 0.915 / 0.949 | 0.998 / 0.572 / 0.727 | {'Safe': 160, 'Suspicious': 334, 'Scam': 539} |
| reported_email_test | noisy_or | 0.1002 | 0.9979 | 0.980 / 0.990 / 0.985 | 1.000 / 0.854 / 0.921 | {'Safe': 249, 'Suspicious': 31, 'Scam': 169} |
| reported_email_test | learned | 0.0504 | 0.9982 | 0.975 / 0.990 / 0.983 | 1.000 / 0.843 / 0.915 | {'Safe': 248, 'Suspicious': 34, 'Scam': 167} |
| indic_ai_written | noisy_or | 0.3966 | 0.9217 | 0.779 / 0.910 / 0.839 | 0.921 / 0.602 / 0.728 | {'Safe': 649, 'Suspicious': 410, 'Scam': 521} |
| indic_ai_written | learned | 0.4604 | 0.9232 | 0.779 / 0.915 / 0.841 | 0.935 / 0.616 / 0.743 | {'Safe': 644, 'Suspicious': 411, 'Scam': 525} |
| ushaar_test | noisy_or | 0.2724 | 0.9649 | 0.808 / 0.940 / 0.869 | 0.974 / 0.567 / 0.717 | {'Safe': 66, 'Suspicious': 39, 'Scam': 39} |
| ushaar_test | learned | 0.2702 | 0.9629 | 0.775 / 0.925 / 0.844 | 0.974 / 0.567 / 0.717 | {'Safe': 64, 'Suspicious': 41, 'Scam': 39} |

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
