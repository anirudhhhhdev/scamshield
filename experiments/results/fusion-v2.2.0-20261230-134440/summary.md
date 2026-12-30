# Fusion comparison, model 2.2.0

Choice: **learned** (learned only if val OOF log-loss <= and PR-AUC >= noisy-OR)

## Validation (combiner: 5-fold out-of-fold)

| fusion | log-loss | Brier | PR-AUC | ROC-AUC |
|---|---|---|---|---|
| noisy_or | 0.2242 | 0.0609 | 0.9802 | 0.9783 |
| learned_oof | 0.1718 | 0.0503 | 0.9837 | 0.9812 |

Operating points chosen on val: {"noisy_or": {"suspicious_score": 61, "scam_score": 83, "uncertain_score": 43}, "learned": {"suspicious_score": 54, "scam_score": 87, "uncertain_score": 35}}

## Test sets

| set | fusion | log-loss | PR-AUC | flag>=Suspicious P / R / F1 | flag=Scam P / R / F1 | verdicts |
|---|---|---|---|---|---|---|
| synthetic_test | noisy_or | 0.2231 | 0.9905 | 0.988 / 0.942 / 0.965 | 1.000 / 0.666 / 0.799 | {'Safe': 1056, 'Suspicious': 389, 'Scam': 901} |
| synthetic_test | learned | 0.1465 | 0.991 | 0.992 / 0.964 / 0.978 | 1.000 / 0.809 / 0.894 | {'Safe': 1032, 'Suspicious': 220, 'Scam': 1094} |
| uci_test | noisy_or | 0.0721 | 0.9849 | 0.978 / 0.906 / 0.941 | 1.000 / 0.792 / 0.884 | {'Safe': 685, 'Suspicious': 13, 'Scam': 76} |
| uci_test | learned | 0.0464 | 0.9847 | 0.978 / 0.906 / 0.941 | 0.987 / 0.802 / 0.885 | {'Safe': 685, 'Suspicious': 11, 'Scam': 78} |
| all_scam_spam_short | noisy_or | 0.7967 | 0.6949 | 0.859 / 0.148 / 0.252 | 0.953 / 0.034 / 0.065 | {'Safe': 7771, 'Suspicious': 491, 'Scam': 127} |
| all_scam_spam_short | learned | 1.056 | 0.624 | 0.632 / 0.157 / 0.252 | 0.585 / 0.051 / 0.093 | {'Safe': 7496, 'Suspicious': 582, 'Scam': 311} |
| reported_sms_test | noisy_or | 0.3027 | 0.9959 | 0.991 / 0.843 / 0.911 | 0.997 / 0.612 / 0.758 | {'Safe': 233, 'Suspicious': 222, 'Scam': 578} |
| reported_sms_test | learned | 0.3031 | 0.9961 | 0.993 / 0.844 / 0.912 | 0.997 / 0.648 / 0.786 | {'Safe': 233, 'Suspicious': 188, 'Scam': 612} |
| reported_email_test | noisy_or | 0.106 | 0.9987 | 0.995 / 0.939 / 0.966 | 1.000 / 0.833 / 0.909 | {'Safe': 262, 'Suspicious': 22, 'Scam': 165} |
| reported_email_test | learned | 0.0545 | 0.9988 | 0.980 / 0.965 / 0.972 | 1.000 / 0.874 / 0.933 | {'Safe': 254, 'Suspicious': 22, 'Scam': 173} |
| indic_ai_written | noisy_or | 0.532 | 0.8584 | 0.712 / 0.863 / 0.780 | 0.818 / 0.621 / 0.706 | {'Safe': 613, 'Suspicious': 362, 'Scam': 605} |
| indic_ai_written | learned | 0.5948 | 0.8908 | 0.712 / 0.903 / 0.796 | 0.824 / 0.789 / 0.806 | {'Safe': 568, 'Suspicious': 249, 'Scam': 763} |

## Hand-written regression set, dev split (not real data)

| fusion | dev |
|---|---|
| noisy_or | 33/35 |
| learned | 33/35 |

## Learned weights

```
{
  "type": "learned",
  "intercept": -0.75507,
  "model_logit_weight": 1.11583,
  "rule_weights": {
    "urgency": 2.52897,
    "asks_secret": 2.18726,
    "upi_collect": 0.18481,
    "impersonation": 1.80955,
    "app_install": 0.11644,
    "threat": 1.29729,
    "extortion": 0.16126,
    "money_lure": 2.33622,
    "fee_first": 0.59669,
    "risky_link": 2.67776,
    "personal_upi": 1.84612,
    "format_anomaly": 0.09906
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
