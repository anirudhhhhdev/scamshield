# Whole system, model 2.3.0, test split

For scams, 'flagged' should be high. For normal messages it should be low.

| set | data | messages | flagged | 95% range | can't tell | called safe |
|---|---|---|---|---|---|---|
| reported_sms | real scam | 941 | 805 (85.5%) | 83.2% - 87.6% | 63 (6.7%) | 73 (7.8%) |
| reported_sms | real normal | 92 | 8 (8.7%) | 4.5% - 16.2% | 4 (4.3%) | 80 (87.0%) |
| reported_email | real scam | 198 | 190 (96.0%) | 92.2% - 97.9% | 6 (3.0%) | 2 (1.0%) |
| reported_email | real normal | 251 | 2 (0.8%) | 0.2% - 2.9% | 4 (1.6%) | 245 (97.6%) |
| uci_sms_spam | real scam | 96 | 87 (90.6%) | 83.1% - 95.0% | 4 (4.2%) | 5 (5.2%) |
| uci_sms_spam | real normal | 678 | 2 (0.3%) | 0.1% - 1.1% | 17 (2.5%) | 659 (97.2%) |
| synthetic_in | synthetic scam | 1353 | 1307 (96.6%) | 95.5% - 97.4% | 2 (0.1%) | 44 (3.2%) |
| synthetic_in | synthetic normal | 993 | 15 (1.5%) | 0.9% - 2.5% | 64 (6.5%) | 914 (92.0%) |
| ushaar_ai_written | synthetic scam | 67 | 60 (89.5%) | 80.0% - 94.8% | 3 (4.5%) | 4 (6.0%) |
| ushaar_ai_written | synthetic normal | 77 | 8 (10.4%) | 5.4% - 19.2% | 10 (13.0%) | 59 (76.6%) |
| indic_ai_written | synthetic scam | 797 | 690 (86.6%) | 84.0% - 88.8% | 60 (7.5%) | 47 (5.9%) |
| indic_ai_written | synthetic normal | 783 | 121 (15.4%) | 13.1% - 18.1% | 146 (18.6%) | 516 (65.9%) |
