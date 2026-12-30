# Whole system, model 2.2.0, val split

For scams, 'flagged' should be high. For normal messages it should be low.

| set | data | messages | flagged | can't tell | called safe |
|---|---|---|---|---|---|
| reported_sms | real scam | 942 | 785 (83.3%) | 63 (6.7%) | 94 (10.0%) |
| reported_sms | real normal | 95 | 6 (6.3%) | 8 (8.4%) | 81 (85.3%) |
| reported_email | real scam | 198 | 187 (94.4%) | 7 (3.5%) | 4 (2.0%) |
| reported_email | real normal | 251 | 4 (1.6%) | 3 (1.2%) | 244 (97.2%) |
| uci_sms_spam | real scam | 97 | 84 (86.6%) | 6 (6.2%) | 7 (7.2%) |
| uci_sms_spam | real normal | 677 | 3 (0.4%) | 11 (1.6%) | 663 (97.9%) |
| synthetic_in | synthetic scam | 932 | 932 (100.0%) | 0 (0.0%) | 0 (0.0%) |
| synthetic_in | synthetic normal | 562 | 44 (7.8%) | 67 (11.9%) | 451 (80.2%) |
| ushaar_ai_written | synthetic scam | 203 | 196 (96.5%) | 6 (3.0%) | 1 (0.5%) |
| ushaar_ai_written | synthetic normal | 360 | 122 (33.9%) | 42 (11.7%) | 196 (54.4%) |
