# Whole system, model 2.1.0, test split

For scams, 'flagged' should be high. For normal messages it should be low.

| set | data | messages | flagged | 95% range | can't tell | called safe |
|---|---|---|---|---|---|---|
| reported_sms | real scam | 941 | 331 (35.2%) | 32.2% - 38.3% | 262 (27.8%) | 348 (37.0%) |
| reported_sms | real normal | 92 | 3 (3.3%) | 1.1% - 9.2% | 12 (13.0%) | 77 (83.7%) |
| reported_email | real scam | 198 | 121 (61.1%) | 54.2% - 67.6% | 37 (18.7%) | 40 (20.2%) |
| reported_email | real normal | 251 | 18 (7.2%) | 4.6% - 11.1% | 74 (29.5%) | 159 (63.3%) |
| uci_sms_spam | real scam | 96 | 87 (90.6%) | 83.1% - 95.0% | 7 (7.3%) | 2 (2.1%) |
| uci_sms_spam | real normal | 678 | 1 (0.1%) | 0.0% - 0.8% | 16 (2.4%) | 661 (97.5%) |
| synthetic_in | synthetic scam | 1353 | 1285 (95.0%) | 93.7% - 96.0% | 46 (3.4%) | 22 (1.6%) |
| synthetic_in | synthetic normal | 993 | 3 (0.3%) | 0.1% - 0.9% | 248 (25.0%) | 742 (74.7%) |
| ushaar_ai_written | synthetic scam | 67 | 57 (85.1%) | 74.7% - 91.7% | 7 (10.4%) | 3 (4.5%) |
| ushaar_ai_written | synthetic normal | 77 | 14 (18.2%) | 11.2% - 28.2% | 20 (26.0%) | 43 (55.8%) |
| indic_ai_written | synthetic scam | 797 | 610 (76.5%) | 73.5% - 79.3% | 109 (13.7%) | 78 (9.8%) |
| indic_ai_written | synthetic normal | 783 | 83 (10.6%) | 8.6% - 13.0% | 298 (38.1%) | 402 (51.3%) |
