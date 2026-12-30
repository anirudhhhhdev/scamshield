# Data audit

| dataset | kind | rows | scam | normal | missing text | missing label | exact duplicates | same letters | test rows also in training | median length | longest |
|---|---|---|---|---|---|---|---|---|---|---|---|
| reported_sms | real | 10302 | 9411 | 891 | 0 | 0 | 0 | 0 | 0 | 114 | 1238 |
| reported_email | real | 4486 | 1980 | 2506 | 0 | 0 | 0 | 0 | 0 | 587 | 2000 |
| uci_sms_spam | real | 5159 | 642 | 4517 | 0 | 0 | 0 | 74 | 18 | 61 | 910 |
| synthetic_in | synthetic | 10364 | 5920 | 4444 | 0 | 0 | 0 | 3455 | 0 | 106 | 182 |
| ushaar_ai_written | synthetic | 5788 | 2167 | 3621 | 0 | 0 | 0 | 0 | 0 | 152 | 313 |
| indic_ai_written | synthetic | 1580 | 797 | 783 | 0 | 0 | 0 | 12 | 9 | 137 | 422 |
| all_scam_spam_short | real | 8389 | 3591 | 4798 | 0 | 0 | 0 | 1336 | 724 | 180 | 320 |

## Effect of the test rows that also occur in training (whole system, v2.3.0)

| dataset | data | flagged, all rows | flagged, without them |
|---|---|---|---|
| uci_sms_spam | scam | 90.6% of 96 | 89.0% of 82 |
| uci_sms_spam | normal | 0.3% of 678 | 0.3% of 674 |
| indic_ai_written | scam | 82.3% of 797 | 82.8% of 792 |
| indic_ai_written | normal | 16.6% of 783 | 16.7% of 779 |
| all_scam_spam_short | scam | 17.7% of 3591 | 18.7% of 3404 |
| all_scam_spam_short | normal | 4.7% of 4798 | 5.2% of 4261 |
