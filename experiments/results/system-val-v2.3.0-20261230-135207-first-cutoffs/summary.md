# Whole system, model 2.3.0, val split

For scams, 'flagged' should be high. For normal messages it should be low.

| set | data | messages | flagged | can't tell | called safe |
|---|---|---|---|---|---|
| reported_sms | real scam | 942 | 858 (91.1%) | 0 (0.0%) | 84 (8.9%) |
| reported_sms | real normal | 95 | 14 (14.7%) | 0 (0.0%) | 81 (85.3%) |
| reported_email | real scam | 198 | 195 (98.5%) | 0 (0.0%) | 3 (1.5%) |
| reported_email | real normal | 251 | 6 (2.4%) | 0 (0.0%) | 245 (97.6%) |
| uci_sms_spam | real scam | 97 | 91 (93.8%) | 0 (0.0%) | 6 (6.2%) |
| uci_sms_spam | real normal | 677 | 7 (1.0%) | 7 (1.0%) | 663 (97.9%) |
| synthetic_in | synthetic scam | 932 | 932 (100.0%) | 0 (0.0%) | 0 (0.0%) |
| synthetic_in | synthetic normal | 562 | 5 (0.9%) | 0 (0.0%) | 557 (99.1%) |
| ushaar_ai_written | synthetic scam | 203 | 202 (99.5%) | 0 (0.0%) | 1 (0.5%) |
| ushaar_ai_written | synthetic normal | 360 | 14 (3.9%) | 0 (0.0%) | 346 (96.1%) |
