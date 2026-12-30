# Whole system, model 2.2.0, test split

For scams, 'flagged' should be high. For normal messages it should be low.

| set | data | messages | flagged | can't tell | called safe |
|---|---|---|---|---|---|
| reported_sms | real scam | 941 | 793 (84.3%) | 56 (5.9%) | 92 (9.8%) |
| reported_sms | real normal | 92 | 6 (6.5%) | 4 (4.3%) | 82 (89.1%) |
| reported_email | real scam | 198 | 191 (96.5%) | 5 (2.5%) | 2 (1.0%) |
| reported_email | real normal | 251 | 4 (1.6%) | 0 (0.0%) | 247 (98.4%) |
| uci_sms_spam | real scam | 96 | 87 (90.6%) | 5 (5.2%) | 4 (4.2%) |
| uci_sms_spam | real normal | 678 | 2 (0.3%) | 15 (2.2%) | 661 (97.5%) |
| synthetic_in | synthetic scam | 1353 | 1304 (96.4%) | 3 (0.2%) | 46 (3.4%) |
| synthetic_in | synthetic normal | 993 | 10 (1.0%) | 47 (4.7%) | 936 (94.3%) |
| indic_ai_written | synthetic scam | 797 | 675 (84.7%) | 87 (10.9%) | 35 (4.4%) |
| indic_ai_written | synthetic normal | 783 | 273 (34.9%) | 161 (20.6%) | 349 (44.6%) |
