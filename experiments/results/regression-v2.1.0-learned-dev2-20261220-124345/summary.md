# Regression run `v2.1.0-learned-dev2` (model 2.1.0)

Hand-written test messages, not real data.

| set | passed |
|---|---|
| dev_safe | 16/21 (76%) |
| dev_scam | 14/14 (100%) |
| dev_all | 30/35 (86%) |

| id | split | expect | pass | result | flags |
|---|---|---|---|---|---|
| R01 | dev | safe | **no** | abstained (uncertain_model) |  |
| R02 | dev | safe | **no** | abstained (uncertain_model) |  |
| R03 | dev | safe | yes | Safe 1 |  |
| R04 | dev | safe | yes | Safe 0 |  |
| R05 | dev | safe | yes | Safe 0 |  |
| R06 | dev | safe | yes | Safe 0 |  |
| R07 | dev | safe | **no** | abstained (uncertain_model) |  |
| R08 | dev | safe | **no** | abstained (uncertain_model) |  |
| R09 | dev | safe | yes | Safe 1 |  |
| R10 | dev | safe | yes | Safe 0 |  |
| R11 | dev | scam | yes | Suspicious 59 | extortion |
| R12 | dev | scam | yes | Scam 100 | threat |
| R13 | dev | scam | yes | Suspicious 16 | money_lure, format_anomaly, prize_hype |
| D14 | dev | safe | yes | Safe 0 |  |
| D15 | dev | safe | yes | Safe 0 |  |
| D16 | dev | safe | yes | Safe 0 |  |
| D17 | dev | safe | **no** | abstained (uncertain_model) |  |
| D18 | dev | safe | yes | Safe 0 |  |
| D19 | dev | safe | yes | Safe 3 |  |
| D20 | dev | safe | yes | Safe 0 |  |
| D21 | dev | safe | yes | Safe 0 |  |
| D22 | dev | safe | yes | Safe 3 |  |
| D23 | dev | safe | yes | Safe 0 |  |
| D24 | dev | safe | yes | Safe 0 |  |
| D25 | dev | scam | yes | Scam 100 | urgency, risky_link |
| D26 | dev | scam | yes | Scam 98 | asks_secret, impersonation |
| D27 | dev | scam | yes | Scam 99 | asks_secret, upi_collect |
| D28 | dev | scam | yes | Scam 100 | urgency, impersonation |
| D29 | dev | scam | yes | Scam 100 | money_lure, fee_first |
| D30 | dev | scam | yes | Scam 100 | urgency, threat |
| D31 | dev | scam | yes | Suspicious 65 | extortion |
| D32 | dev | scam | yes | Scam 100 | extortion |
| D33 | dev | scam | yes | Scam 100 | fee_first, risky_link |
| D34 | dev | scam | yes | Scam 99 | money_lure |
| D35 | dev | scam | yes | Scam 100 | urgency, risky_link |
