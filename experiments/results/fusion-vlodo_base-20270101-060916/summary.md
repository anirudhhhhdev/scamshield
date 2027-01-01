# Fusion comparison, model lodo_base

Choice: **learned** (learned only if val OOF log-loss <= and PR-AUC >= noisy-OR)

## Validation (combiner: 5-fold out-of-fold)

| fusion | log-loss | Brier | PR-AUC | ROC-AUC |
|---|---|---|---|---|
| noisy_or | 0.2242 | 0.0609 | 0.9802 | 0.9783 |
| learned_oof | 0.1718 | 0.0503 | 0.9837 | 0.9812 |

Operating points chosen on val: {"noisy_or": {"suspicious_score": 68, "scam_score": 78, "uncertain_score": 35}, "learned": {"suspicious_score": 65, "scam_score": 83, "uncertain_score": 23}}

## Test sets

| set | fusion | log-loss | PR-AUC | flag>=Suspicious P / R / F1 | flag=Scam P / R / F1 | verdicts |
|---|---|---|---|---|---|---|
| ushaar_all | noisy_or | 0.4921 | 0.9006 | 0.701 / 0.908 / 0.791 | 0.782 / 0.822 / 0.802 | {'Safe': 2923, 'Suspicious': 514, 'Scam': 2207} |
| ushaar_all | learned | 0.5826 | 0.9305 | 0.675 / 0.961 / 0.793 | 0.754 / 0.922 / 0.830 | {'Safe': 2652, 'Suspicious': 426, 'Scam': 2566} |

## Hand-written regression set, dev split (not real data)

| fusion | dev |
|---|---|
| noisy_or | 31/35 |
| learned | 32/35 |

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
    "service_block",
    "verify_request",
    "asks_details",
    "asks_action",
    "risky_email",
    "non_official_sender",
    "prize_hype"
  ],
  "C": 1.0,
  "fitted_on": "val",
  "min_hits": 20
}
```
