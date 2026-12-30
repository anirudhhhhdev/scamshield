# Whole system, model 2.1.0, val split

For scams, 'flagged' should be high. For normal messages it should be low.

| set | data | messages | flagged | can't tell | called safe |
|---|---|---|---|---|---|
| reported_sms | real scam | 942 | 321 (34.1%) | 266 (28.2%) | 355 (37.7%) |
| reported_sms | real normal | 95 | 2 (2.1%) | 14 (14.7%) | 79 (83.2%) |
| reported_email | real scam | 198 | 126 (63.6%) | 27 (13.6%) | 45 (22.7%) |
| reported_email | real normal | 251 | 15 (6.0%) | 75 (29.9%) | 161 (64.1%) |
| uci_sms_spam | real scam | 97 | 78 (80.4%) | 3 (3.1%) | 16 (16.5%) |
| uci_sms_spam | real normal | 677 | 0 (0.0%) | 12 (1.8%) | 665 (98.2%) |
| synthetic_in | synthetic scam | 932 | 920 (98.7%) | 0 (0.0%) | 12 (1.3%) |
| synthetic_in | synthetic normal | 562 | 3 (0.5%) | 223 (39.7%) | 336 (59.8%) |
