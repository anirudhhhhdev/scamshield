# Whole system, model 2.4.0, val split

For scams, 'flagged' should be high. For normal messages it should be low.

| set | data | messages | flagged | 95% range | can't tell | called safe |
|---|---|---|---|---|---|---|
| reported_sms | real scam | 942 | 766 (81.3%) | 78.7% - 83.7% | 106 (11.2%) | 70 (7.4%) |
| reported_sms | real normal | 95 | 9 (9.5%) | 5.1% - 17.0% | 8 (8.4%) | 78 (82.1%) |
| reported_email | real scam | 198 | 187 (94.4%) | 90.3% - 96.9% | 8 (4.0%) | 3 (1.5%) |
| reported_email | real normal | 251 | 0 (0.0%) | 0.0% - 1.5% | 7 (2.8%) | 244 (97.2%) |
| uci_sms_spam | real scam | 97 | 85 (87.6%) | 79.6% - 92.8% | 7 (7.2%) | 5 (5.1%) |
| uci_sms_spam | real normal | 677 | 2 (0.3%) | 0.1% - 1.1% | 15 (2.2%) | 660 (97.5%) |
| synthetic_in | synthetic scam | 932 | 931 (99.9%) | 99.4% - 100.0% | 1 (0.1%) | 0 (0.0%) |
| synthetic_in | synthetic normal | 562 | 3 (0.5%) | 0.2% - 1.6% | 3 (0.5%) | 556 (98.9%) |
| ushaar_ai_written | synthetic scam | 203 | 196 (96.5%) | 93.0% - 98.3% | 6 (3.0%) | 1 (0.5%) |
| ushaar_ai_written | synthetic normal | 360 | 11 (3.1%) | 1.7% - 5.4% | 19 (5.3%) | 330 (91.7%) |
