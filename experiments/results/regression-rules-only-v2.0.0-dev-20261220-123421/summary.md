# Regression run `rules-only-v2.0.0-dev` (model 2.0.0)

Hand-written test messages, not real data.

| set | passed |
|---|---|
| dev_safe | 10/21 (48%) |
| dev_scam | 12/14 (86%) |
| dev_all | 22/35 (63%) |

| id | split | expect | pass | result | flags |
|---|---|---|---|---|---|
| R01 | dev | safe | **no** | abstained (uncertain_model) |  |
| R02 | dev | safe | **no** | Scam 80 |  |
| R03 | dev | safe | **no** | abstained (uncertain_model) |  |
| R04 | dev | safe | yes | Safe 17 |  |
| R05 | dev | safe | yes | Safe 2 |  |
| R06 | dev | safe | yes | Safe 9 |  |
| R07 | dev | safe | **no** | abstained (uncertain_model) |  |
| R08 | dev | safe | **no** | abstained (uncertain_model) |  |
| R09 | dev | safe | **no** | abstained (uncertain_model) |  |
| R10 | dev | safe | yes | Safe 15 |  |
| R11 | dev | scam | yes | Suspicious 62 | threat |
| R12 | dev | scam | **no** | Scam 91 but category sextortion_threat | threat |
| R13 | dev | scam | yes | Suspicious 38 | money_lure, format_anomaly, prize_hype |
| D14 | dev | safe | **no** | abstained (uncertain_model) |  |
| D15 | dev | safe | **no** | abstained (uncertain_model) |  |
| D16 | dev | safe | yes | Safe 2 |  |
| D17 | dev | safe | **no** | abstained (uncertain_model) |  |
| D18 | dev | safe | **no** | abstained (uncertain_model) |  |
| D19 | dev | safe | **no** | abstained (uncertain_model) |  |
| D20 | dev | safe | yes | Safe 4 |  |
| D21 | dev | safe | yes | Safe 14 |  |
| D22 | dev | safe | yes | Safe 8 |  |
| D23 | dev | safe | yes | Safe 2 |  |
| D24 | dev | safe | yes | Safe 3 |  |
| D25 | dev | scam | yes | Scam 94 | urgency, risky_link |
| D26 | dev | scam | yes | Scam 76 | asks_secret, impersonation |
| D27 | dev | scam | yes | Scam 91 | asks_secret, upi_collect |
| D28 | dev | scam | yes | Scam 90 | urgency, impersonation |
| D29 | dev | scam | yes | Scam 93 | money_lure, fee_first |
| D30 | dev | scam | **no** | Scam 88 but category sextortion_threat | urgency, threat |
| D31 | dev | scam | yes | Scam 72 | threat |
| D32 | dev | scam | yes | Scam 92 | threat |
| D33 | dev | scam | yes | Scam 91 | fee_first, risky_link |
| D34 | dev | scam | yes | Scam 87 | money_lure |
| D35 | dev | scam | yes | Scam 92 | urgency, risky_link |
