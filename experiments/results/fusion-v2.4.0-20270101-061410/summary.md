# Fusion comparison, model 2.4.0

Choice: **learned** (learned only if val OOF log-loss <= and PR-AUC >= noisy-OR)

## Validation (combiner: 5-fold out-of-fold)

| fusion | log-loss | Brier | PR-AUC | ROC-AUC |
|---|---|---|---|---|
| noisy_or | 0.1598 | 0.0392 | 0.9902 | 0.9896 |
| learned_oof | 0.1217 | 0.0337 | 0.9906 | 0.9902 |

Operating points chosen on val: {"noisy_or": {"suspicious_score": 65, "scam_score": 78, "uncertain_score": 40}, "learned": {"suspicious_score": 65, "scam_score": 84, "uncertain_score": 37}}

## Test sets

| set | fusion | log-loss | PR-AUC | flag>=Suspicious P / R / F1 | flag=Scam P / R / F1 | verdicts |
|---|---|---|---|---|---|---|
| synthetic_test | noisy_or | 0.1404 | 0.9975 | 0.993 / 0.948 / 0.970 | 1.000 / 0.881 / 0.937 | {'Safe': 1055, 'Suspicious': 99, 'Scam': 1192} |
| synthetic_test | learned | 0.0815 | 0.9978 | 0.991 / 0.966 / 0.978 | 1.000 / 0.905 / 0.950 | {'Safe': 1027, 'Suspicious': 94, 'Scam': 1225} |
| uci_test | noisy_or | 0.0621 | 0.9835 | 0.989 / 0.906 / 0.946 | 1.000 / 0.906 / 0.951 | {'Safe': 686, 'Suspicious': 1, 'Scam': 87} |
| uci_test | learned | 0.0448 | 0.985 | 0.989 / 0.917 / 0.951 | 1.000 / 0.906 / 0.951 | {'Safe': 685, 'Suspicious': 2, 'Scam': 87} |
| all_scam_spam_short | noisy_or | 0.8744 | 0.6822 | 0.851 / 0.163 / 0.274 | 0.907 / 0.095 / 0.172 | {'Safe': 7700, 'Suspicious': 314, 'Scam': 375} |
| all_scam_spam_short | learned | 0.9764 | 0.6561 | 0.740 / 0.179 / 0.289 | 0.814 / 0.105 / 0.185 | {'Safe': 7519, 'Suspicious': 408, 'Scam': 462} |
| reported_sms_test | noisy_or | 0.2969 | 0.9965 | 0.994 / 0.844 / 0.913 | 0.996 / 0.761 / 0.863 | {'Safe': 234, 'Suspicious': 80, 'Scam': 719} |
| reported_sms_test | learned | 0.2344 | 0.9966 | 0.993 / 0.860 / 0.921 | 0.996 / 0.773 / 0.870 | {'Safe': 218, 'Suspicious': 85, 'Scam': 730} |
| reported_email_test | noisy_or | 0.0999 | 0.9979 | 0.995 / 0.934 / 0.964 | 0.995 / 0.909 / 0.950 | {'Safe': 263, 'Suspicious': 5, 'Scam': 181} |
| reported_email_test | learned | 0.051 | 0.9982 | 0.990 / 0.965 / 0.977 | 0.995 / 0.929 / 0.961 | {'Safe': 256, 'Suspicious': 8, 'Scam': 185} |
| indic_ai_written | noisy_or | 0.3546 | 0.9381 | 0.868 / 0.860 / 0.864 | 0.908 / 0.765 / 0.831 | {'Safe': 791, 'Suspicious': 117, 'Scam': 672} |
| indic_ai_written | learned | 0.4 | 0.9398 | 0.849 / 0.890 / 0.869 | 0.894 / 0.814 / 0.852 | {'Safe': 745, 'Suspicious': 109, 'Scam': 726} |
| ushaar_test | noisy_or | 0.2707 | 0.9702 | 0.952 / 0.895 / 0.923 | 0.982 / 0.791 / 0.876 | {'Safe': 81, 'Suspicious': 9, 'Scam': 54} |
| ushaar_test | learned | 0.2743 | 0.9655 | 0.871 / 0.910 / 0.890 | 0.982 / 0.806 / 0.885 | {'Safe': 74, 'Suspicious': 15, 'Scam': 55} |

## Hand-written regression set, dev split (not real data)

| fusion | dev |
|---|---|
| noisy_or | 33/35 |
| learned | 33/35 |

## Learned weights

```
{
  "type": "learned",
  "intercept": -0.26911,
  "model_logit_weight": 1.06402,
  "rule_weights": {
    "urgency": 1.57361,
    "asks_secret": 1.48479,
    "upi_collect": 0.07657,
    "impersonation": 1.01616,
    "app_install": 0.29908,
    "threat": 0.0,
    "extortion": 0.04754,
    "money_lure": 1.26171,
    "fee_first": 1.27261,
    "risky_link": 1.263,
    "personal_upi": 1.89414,
    "format_anomaly": 0.38227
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
