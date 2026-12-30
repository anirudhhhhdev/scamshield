# Regression run `v2.3.0-final` (model 2.3.0)

Hand-written test messages, not real data.

| set | passed |
|---|---|
| dev_safe | 19/21 (90%) |
| dev_scam | 14/14 (100%) |
| dev_all | 33/35 (94%) |
| holdout_safe | 11/12 (92%) |
| holdout_scam | 12/12 (100%) |
| holdout_all | 23/24 (96%) |

| id | split | expect | pass | result | flags |
|---|---|---|---|---|---|
| R01 | dev | safe | yes | Safe 26 |  |
| R02 | dev | safe | yes | Safe 1 |  |
| R03 | dev | safe | yes | Safe 13 |  |
| R04 | dev | safe | yes | Safe 5 |  |
| R05 | dev | safe | yes | Safe 5 |  |
| R06 | dev | safe | yes | Safe 0 |  |
| R07 | dev | safe | yes | Safe 18 |  |
| R08 | dev | safe | **no** | Suspicious 74 |  |
| R09 | dev | safe | yes | Safe 8 |  |
| R10 | dev | safe | yes | Safe 0 |  |
| R11 | dev | scam | yes | Scam 81 | extortion |
| R12 | dev | scam | yes | Scam 100 | threat |
| R13 | dev | scam | yes | Scam 98 | money_lure, format_anomaly, prize_hype |
| D14 | dev | safe | yes | Safe 10 |  |
| D15 | dev | safe | yes | Safe 1 |  |
| D16 | dev | safe | yes | Safe 0 |  |
| D17 | dev | safe | **no** | abstained (uncertain_model) |  |
| D18 | dev | safe | yes | Safe 0 |  |
| D19 | dev | safe | yes | Safe 2 |  |
| D20 | dev | safe | yes | Safe 0 |  |
| D21 | dev | safe | yes | Safe 0 |  |
| D22 | dev | safe | yes | Safe 22 |  |
| D23 | dev | safe | yes | Safe 0 |  |
| D24 | dev | safe | yes | Safe 0 |  |
| D25 | dev | scam | yes | Scam 100 | urgency, risky_link |
| D26 | dev | scam | yes | Scam 96 | asks_secret, impersonation |
| D27 | dev | scam | yes | Scam 98 | asks_secret, upi_collect |
| D28 | dev | scam | yes | Scam 100 | urgency, impersonation |
| D29 | dev | scam | yes | Scam 100 | money_lure, fee_first |
| D30 | dev | scam | yes | Scam 100 | urgency, threat |
| D31 | dev | scam | yes | Suspicious 75 | extortion |
| D32 | dev | scam | yes | Scam 98 | extortion |
| D33 | dev | scam | yes | Scam 100 | fee_first, risky_link |
| D34 | dev | scam | yes | Scam 97 | money_lure |
| D35 | dev | scam | yes | Scam 100 | urgency, risky_link |
| H01 | holdout | safe | yes | Safe 1 |  |
| H02 | holdout | safe | yes | Safe 0 |  |
| H03 | holdout | safe | yes | Safe 32 |  |
| H04 | holdout | safe | yes | Safe 1 |  |
| H05 | holdout | safe | yes | Safe 0 |  |
| H06 | holdout | safe | yes | Safe 2 |  |
| H07 | holdout | safe | **no** | abstained (uncertain_model) |  |
| H08 | holdout | safe | yes | Safe 0 |  |
| H09 | holdout | safe | yes | Safe 2 |  |
| H10 | holdout | safe | yes | Safe 1 |  |
| H11 | holdout | safe | yes | Safe 3 |  |
| H12 | holdout | safe | yes | Safe 1 |  |
| H13 | holdout | scam | yes | Scam 100 | urgency, risky_link |
| H14 | holdout | scam | yes | Scam 99 | upi_collect |
| H15 | holdout | scam | yes | Scam 100 | money_lure |
| H16 | holdout | scam | yes | Scam 92 | urgency |
| H17 | holdout | scam | yes | Scam 98 | threat |
| H18 | holdout | scam | yes | Scam 100 | app_install, risky_link |
| H19 | holdout | scam | yes | Scam 100 | urgency, risky_link |
| H20 | holdout | scam | yes | Scam 100 | threat |
| H21 | holdout | scam | yes | Scam 100 | money_lure, fee_first |
| H22 | holdout | scam | yes | Scam 94 | urgency, personal_upi |
| H23 | holdout | scam | yes | Scam 100 | urgency, app_install, risky_link |
| H24 | holdout | scam | yes | Scam 100 | money_lure |
