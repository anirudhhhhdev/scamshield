# Fusion comparison, model lodo_pairs

Choice: **learned** (learned only if val OOF log-loss <= and PR-AUC >= noisy-OR)

## Validation (combiner: 5-fold out-of-fold)

| fusion | log-loss | Brier | PR-AUC | ROC-AUC |
|---|---|---|---|---|
| noisy_or | 0.2289 | 0.0632 | 0.9775 | 0.9757 |
| learned_oof | 0.171 | 0.0495 | 0.9837 | 0.9813 |

Operating points chosen on val: {"noisy_or": {"suspicious_score": 67, "scam_score": 80, "uncertain_score": 30}, "learned": {"suspicious_score": 65, "scam_score": 82, "uncertain_score": 19}}

## Test sets

| set | fusion | log-loss | PR-AUC | flag>=Suspicious P / R / F1 | flag=Scam P / R / F1 | verdicts |
|---|---|---|---|---|---|---|
| ushaar_all | noisy_or | 0.4576 | 0.9162 | 0.713 / 0.919 / 0.803 | 0.824 / 0.822 / 0.823 | {'Safe': 2936, 'Suspicious': 612, 'Scam': 2096} |
| ushaar_all | learned | 0.6199 | 0.919 | 0.693 / 0.959 / 0.805 | 0.757 / 0.920 / 0.831 | {'Safe': 2738, 'Suspicious': 354, 'Scam': 2552} |

## Hand-written regression set, dev split (not real data)

| fusion | dev |
|---|---|
| noisy_or | 31/35 |
| learned | 31/35 |

## Learned weights

```
{
  "type": "learned",
  "intercept": -0.71534,
  "model_logit_weight": 1.01451,
  "rule_weights": {
    "urgency": 2.29761,
    "asks_secret": 1.84142,
    "upi_collect": 0.16124,
    "impersonation": 1.6579,
    "app_install": 0.09058,
    "threat": 0.48178,
    "extortion": 0.08561,
    "money_lure": 2.15476,
    "fee_first": 0.48364,
    "risky_link": 4.29699,
    "personal_upi": 1.79965,
    "format_anomaly": 0.11711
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
