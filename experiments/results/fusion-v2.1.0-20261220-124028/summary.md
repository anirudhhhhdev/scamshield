# Fusion comparison, model 2.1.0

Choice: **learned** (learned only if val OOF log-loss <= and PR-AUC >= noisy-OR)

## Validation (combiner: 5-fold out-of-fold)

| fusion | log-loss | Brier | PR-AUC | ROC-AUC |
|---|---|---|---|---|
| noisy_or | 0.1377 | 0.0306 | 0.9968 | 0.9964 |
| learned_oof | 0.0445 | 0.0075 | 0.9979 | 0.9973 |

Operating points chosen on val: {"noisy_or": {"suspicious_score": 59, "scam_score": 60}, "learned": {"suspicious_score": 85, "scam_score": 86}}

## Test sets

| set | fusion | log-loss | PR-AUC | flag>=Suspicious P / R / F1 | flag=Scam P / R / F1 | verdicts |
|---|---|---|---|---|---|---|
| synthetic_test | noisy_or | 0.1454 | 0.9984 | 0.983 / 0.956 / 0.969 | 0.989 / 0.953 / 0.970 | {'Safe': 1030, 'Suspicious': 12, 'Scam': 1304} |
| synthetic_test | learned | 0.0593 | 0.999 | 0.998 / 0.950 / 0.973 | 1.000 / 0.947 / 0.973 | {'Safe': 1058, 'Suspicious': 7, 'Scam': 1281} |
| uci_test | noisy_or | 0.0404 | 0.9895 | 0.989 / 0.938 / 0.963 | 1.000 / 0.938 / 0.968 | {'Safe': 683, 'Suspicious': 1, 'Scam': 90} |
| uci_test | learned | 0.0349 | 0.9884 | 0.989 / 0.906 / 0.946 | 1.000 / 0.906 / 0.951 | {'Safe': 686, 'Suspicious': 1, 'Scam': 87} |
| all_scam_spam_short | noisy_or | 1.3748 | 0.3919 | 0.300 / 0.127 / 0.178 | 0.295 / 0.122 / 0.173 | {'Safe': 6871, 'Suspicious': 33, 'Scam': 1485} |
| all_scam_spam_short | learned | 2.0792 | 0.3909 | 0.314 / 0.040 / 0.070 | 0.317 / 0.038 / 0.068 | {'Safe': 7937, 'Suspicious': 20, 'Scam': 432} |

## Hand-written regression set, dev split (not real data)

| fusion | dev |
|---|---|
| noisy_or | 30/35 |
| learned | 30/35 |

## Learned weights

```
{
  "type": "learned",
  "intercept": -1.73951,
  "model_logit_weight": 1.20792,
  "rule_weights": {
    "urgency": 3.96025,
    "asks_secret": 3.41037,
    "upi_collect": 0.03786,
    "impersonation": 2.43056,
    "app_install": 0.19867,
    "threat": 1.99805,
    "money_lure": 3.07993,
    "fee_first": 2.16448,
    "risky_link": 2.91681,
    "personal_upi": 0.75256,
    "format_anomaly": -0.24721
  },
  "residual_rules": [
    "non_official_sender",
    "prize_hype"
  ],
  "C": 1.0,
  "fitted_on": "val",
  "min_hits": 20
}
```
