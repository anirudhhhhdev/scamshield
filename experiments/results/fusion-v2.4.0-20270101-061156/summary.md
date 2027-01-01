# Fusion comparison, model 2.4.0

Choice: **learned** (learned only if val OOF log-loss <= and PR-AUC >= noisy-OR)

## Validation (combiner: 5-fold out-of-fold)

| fusion | log-loss | Brier | PR-AUC | ROC-AUC |
|---|---|---|---|---|
| noisy_or | 0.175 | 0.0453 | 0.9878 | 0.9872 |
| learned_oof | 0.1285 | 0.0372 | 0.9902 | 0.9895 |

Operating points chosen on val: {"noisy_or": {"suspicious_score": 69, "scam_score": 78, "uncertain_score": 34}, "learned": {"suspicious_score": 70, "scam_score": 81, "uncertain_score": 34}}

## Test sets

| set | fusion | log-loss | PR-AUC | flag>=Suspicious P / R / F1 | flag=Scam P / R / F1 | verdicts |
|---|---|---|---|---|---|---|
| synthetic_test | noisy_or | 0.1404 | 0.9975 | 0.997 / 0.937 / 0.966 | 1.000 / 0.881 / 0.937 | {'Safe': 1074, 'Suspicious': 80, 'Scam': 1192} |
| synthetic_test | learned | 0.082 | 0.9978 | 0.998 / 0.964 / 0.981 | 1.000 / 0.908 / 0.952 | {'Safe': 1039, 'Suspicious': 78, 'Scam': 1229} |
| uci_test | noisy_or | 0.0621 | 0.9835 | 0.989 / 0.906 / 0.946 | 1.000 / 0.906 / 0.951 | {'Safe': 686, 'Suspicious': 1, 'Scam': 87} |
| uci_test | learned | 0.0438 | 0.986 | 0.989 / 0.906 / 0.946 | 0.989 / 0.906 / 0.946 | {'Safe': 686, 'Suspicious': 0, 'Scam': 88} |
| all_scam_spam_short | noisy_or | 0.8744 | 0.6822 | 0.869 / 0.140 / 0.241 | 0.907 / 0.095 / 0.172 | {'Safe': 7810, 'Suspicious': 204, 'Scam': 375} |
| all_scam_spam_short | learned | 1.0303 | 0.6072 | 0.621 / 0.146 / 0.236 | 0.591 / 0.107 / 0.181 | {'Safe': 7547, 'Suspicious': 191, 'Scam': 651} |
| reported_sms_test | noisy_or | 0.2969 | 0.9965 | 0.994 / 0.818 / 0.897 | 0.996 / 0.761 / 0.863 | {'Safe': 258, 'Suspicious': 56, 'Scam': 719} |
| reported_sms_test | learned | 0.2475 | 0.9966 | 0.994 / 0.824 / 0.901 | 0.996 / 0.776 / 0.872 | {'Safe': 253, 'Suspicious': 47, 'Scam': 733} |
| reported_email_test | noisy_or | 0.0999 | 0.9979 | 0.995 / 0.934 / 0.964 | 0.995 / 0.909 / 0.950 | {'Safe': 263, 'Suspicious': 5, 'Scam': 181} |
| reported_email_test | learned | 0.0522 | 0.9982 | 0.995 / 0.960 / 0.977 | 0.995 / 0.934 / 0.964 | {'Safe': 258, 'Suspicious': 5, 'Scam': 186} |
| indic_ai_written | noisy_or | 0.3546 | 0.9381 | 0.878 / 0.841 / 0.859 | 0.908 / 0.765 / 0.831 | {'Safe': 817, 'Suspicious': 91, 'Scam': 672} |
| indic_ai_written | learned | 0.3862 | 0.9421 | 0.864 / 0.873 / 0.868 | 0.892 / 0.823 / 0.856 | {'Safe': 774, 'Suspicious': 71, 'Scam': 735} |
| ushaar_test | noisy_or | 0.2707 | 0.9702 | 0.952 / 0.881 / 0.915 | 0.982 / 0.791 / 0.876 | {'Safe': 82, 'Suspicious': 8, 'Scam': 54} |
| ushaar_test | learned | 0.3805 | 0.9418 | 0.808 / 0.881 / 0.843 | 0.866 / 0.866 / 0.866 | {'Safe': 71, 'Suspicious': 6, 'Scam': 67} |

## Hand-written regression set, dev split (not real data)

| fusion | dev |
|---|---|
| noisy_or | 33/35 |
| learned | 33/35 |

## Learned weights

```
{
  "type": "learned",
  "intercept": -0.39104,
  "model_logit_weight": 1.02439,
  "rule_weights": {
    "urgency": 1.59377,
    "asks_secret": 1.58187,
    "upi_collect": 0.08651,
    "impersonation": 1.01647,
    "app_install": 0.13004,
    "threat": 0.0,
    "extortion": 0.04589,
    "money_lure": 1.30428,
    "fee_first": 1.39057,
    "risky_link": 2.81036,
    "personal_upi": 2.00518,
    "format_anomaly": 0.37692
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
