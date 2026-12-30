# Whole system, model 2.3.0, test split

For scams, 'flagged' should be high. For normal messages it should be low.

| set | data | messages | flagged | can't tell | called safe |
|---|---|---|---|---|---|
| reported_sms | real scam | 941 | 860 (91.4%) | 1 (0.1%) | 80 (8.5%) |
| reported_sms | real normal | 92 | 12 (13.0%) | 0 (0.0%) | 80 (87.0%) |
| reported_email | real scam | 198 | 196 (99.0%) | 0 (0.0%) | 2 (1.0%) |
| reported_email | real normal | 251 | 5 (2.0%) | 0 (0.0%) | 246 (98.0%) |
| uci_sms_spam | real scam | 96 | 90 (93.8%) | 0 (0.0%) | 6 (6.2%) |
| uci_sms_spam | real normal | 678 | 5 (0.7%) | 13 (1.9%) | 660 (97.4%) |
| synthetic_in | synthetic scam | 1353 | 1308 (96.7%) | 0 (0.0%) | 45 (3.3%) |
| synthetic_in | synthetic normal | 993 | 67 (6.8%) | 0 (0.0%) | 926 (93.2%) |
| ushaar_ai_written | synthetic scam | 67 | 62 (92.5%) | 0 (0.0%) | 5 (7.5%) |
| ushaar_ai_written | synthetic normal | 77 | 18 (23.4%) | 0 (0.0%) | 59 (76.6%) |
| indic_ai_written | synthetic scam | 797 | 684 (85.8%) | 57 (7.1%) | 56 (7.0%) |
| indic_ai_written | synthetic normal | 783 | 186 (23.8%) | 71 (9.1%) | 526 (67.2%) |
