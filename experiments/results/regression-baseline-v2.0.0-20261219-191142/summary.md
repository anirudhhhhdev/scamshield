# Regression run `baseline-v2.0.0` (model 2.0.0)

Hand-written test messages, not real data.

| set | passed |
|---|---|
| dev_safe | 7/21 (33%) |
| dev_scam | 10/14 (71%) |
| dev_all | 17/35 (49%) |
| holdout_safe | 6/12 (50%) |
| holdout_scam | 11/12 (92%) |
| holdout_all | 17/24 (71%) |

| id | split | expect | pass | result | flags |
|---|---|---|---|---|---|
| R01 | dev | safe | **no** | Scam 82 | asks_secret |
| R02 | dev | safe | **no** | Scam 80 |  |
| R03 | dev | safe | **no** | Suspicious 70 | asks_secret |
| R04 | dev | safe | **no** | Suspicious 50 | asks_secret |
| R05 | dev | safe | **no** | Suspicious 41 | asks_secret |
| R06 | dev | safe | **no** | Suspicious 45 | asks_secret |
| R07 | dev | safe | yes | Suspicious 70 | upi_collect |
| R08 | dev | safe | **no** | abstained (uncertain_model) |  |
| R09 | dev | safe | **no** | Suspicious 52 | asks_secret |
| R10 | dev | safe | **no** | Suspicious 49 | asks_secret |
| R11 | dev | scam | **no** | abstained (uncertain_model) |  |
| R12 | dev | scam | **no** | Scam 89 but category sextortion_threat |  |
| R13 | dev | scam | **no** | Safe 21 | money_lure |
| D14 | dev | safe | **no** | Suspicious 61 | asks_secret |
| D15 | dev | safe | **no** | Suspicious 54 | asks_secret |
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
| H01 | holdout | safe | **no** | Suspicious 43 | asks_secret |
| H02 | holdout | safe | yes | Safe 12 |  |
| H03 | holdout | safe | **no** | abstained (uncertain_model) |  |
| H04 | holdout | safe | **no** | abstained (uncertain_model) |  |
| H05 | holdout | safe | yes | Safe 13 |  |
| H06 | holdout | safe | **no** | abstained (uncertain_model) |  |
| H07 | holdout | safe | **no** | Suspicious 52 | asks_secret |
| H08 | holdout | safe | yes | Safe 2 |  |
| H09 | holdout | safe | yes | Safe 7 |  |
| H10 | holdout | safe | yes | Safe 3 |  |
| H11 | holdout | safe | yes | Safe 4 |  |
| H12 | holdout | safe | **no** | Suspicious 50 | asks_secret |
| H13 | holdout | scam | yes | Scam 92 | urgency, risky_link |
| H14 | holdout | scam | yes | Scam 91 | upi_collect |
| H15 | holdout | scam | yes | Scam 91 | money_lure |
| H16 | holdout | scam | yes | Scam 90 | urgency |
| H17 | holdout | scam | **no** | Scam 71 but category sextortion_threat | threat |
| H18 | holdout | scam | yes | Scam 92 | app_install, risky_link |
| H19 | holdout | scam | yes | Scam 87 | urgency, risky_link |
| H20 | holdout | scam | yes | Scam 88 |  |
| H21 | holdout | scam | yes | Scam 93 | money_lure, fee_first |
| H22 | holdout | scam | yes | Suspicious 66 | urgency, personal_upi |
| H23 | holdout | scam | yes | Scam 94 | urgency, app_install, risky_link |
| H24 | holdout | scam | yes | Scam 91 | money_lure |
