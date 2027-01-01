# Whole system, model 2.3.0, val split

For scams, 'flagged' should be high. For normal messages it should be low.

| set | data | messages | flagged | 95% range | can't tell | called safe |
|---|---|---|---|---|---|---|
| reported_sms | real scam | 942 | 796 (84.5%) | 82.0% - 86.7% | 80 (8.5%) | 66 (7.0%) |
| reported_sms | real normal | 95 | 10 (10.5%) | 5.8% - 18.3% | 6 (6.3%) | 79 (83.2%) |
| reported_email | real scam | 198 | 190 (96.0%) | 92.2% - 97.9% | 5 (2.5%) | 3 (1.5%) |
| reported_email | real normal | 251 | 3 (1.2%) | 0.4% - 3.5% | 5 (2.0%) | 243 (96.8%) |
| uci_sms_spam | real scam | 97 | 85 (87.6%) | 79.6% - 92.8% | 7 (7.2%) | 5 (5.1%) |
| uci_sms_spam | real normal | 677 | 3 (0.4%) | 0.1% - 1.3% | 14 (2.1%) | 660 (97.5%) |
| synthetic_in | synthetic scam | 932 | 931 (99.9%) | 99.4% - 100.0% | 1 (0.1%) | 0 (0.0%) |
| synthetic_in | synthetic normal | 562 | 3 (0.5%) | 0.2% - 1.6% | 3 (0.5%) | 556 (98.9%) |
| ushaar_ai_written | synthetic scam | 203 | 200 (98.5%) | 95.8% - 99.5% | 2 (1.0%) | 1 (0.5%) |
| ushaar_ai_written | synthetic normal | 360 | 10 (2.8%) | 1.5% - 5.0% | 10 (2.8%) | 340 (94.4%) |
