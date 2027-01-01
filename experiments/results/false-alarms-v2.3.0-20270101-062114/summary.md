# The "own place" rule, model 2.3.0

false_alarm_messages: 40 messages written by hand for this project, not real. Other sets: training and validation parts.

## Without the rule

| set | data | messages | flagged | 95% range | can't tell | called safe |
|---|---|---|---|---|---|---|
| false_alarm_messages | hand-written scam | 16 | 15 (93.8%) | 71.7% - 98.9% | 0 (0.0%) | 1 (6.2%) |
| false_alarm_messages | hand-written normal | 24 | 4 (16.7%) | 6.7% - 35.9% | 0 (0.0%) | 20 (83.3%) |
| reported_sms | real scam | 8470 | 7408 (87.5%) | 86.7% - 88.1% | 591 (7.0%) | 471 (5.6%) |
| reported_sms | real normal | 799 | 11 (1.4%) | 0.8% - 2.5% | 10 (1.2%) | 778 (97.4%) |
| reported_email | real scam | 1782 | 1751 (98.3%) | 97.5% - 98.8% | 22 (1.2%) | 9 (0.5%) |
| reported_email | real normal | 2255 | 11 (0.5%) | 0.3% - 0.9% | 25 (1.1%) | 2219 (98.4%) |
| uci_sms_spam | real scam | 546 | 508 (93.0%) | 90.6% - 94.9% | 33 (6.0%) | 5 (0.9%) |
| uci_sms_spam | real normal | 3839 | 6 (0.2%) | 0.1% - 0.3% | 79 (2.1%) | 3754 (97.8%) |
| synthetic_in | synthetic scam | 4567 | 4565 (100.0%) | 99.8% - 100.0% | 2 (0.0%) | 0 (0.0%) |
| synthetic_in | synthetic normal | 3451 | 10 (0.3%) | 0.2% - 0.5% | 3 (0.1%) | 3438 (99.6%) |
| ushaar_ai_written | synthetic scam | 2100 | 2081 (99.1%) | 98.6% - 99.4% | 14 (0.7%) | 5 (0.2%) |
| ushaar_ai_written | synthetic normal | 3544 | 37 (1.0%) | 0.8% - 1.4% | 49 (1.4%) | 3458 (97.6%) |

## With the rule

| set | data | messages | flagged | 95% range | can't tell | called safe |
|---|---|---|---|---|---|---|
| false_alarm_messages | hand-written scam | 16 | 15 (93.8%) | 71.7% - 98.9% | 0 (0.0%) | 1 (6.2%) |
| false_alarm_messages | hand-written normal | 24 | 3 (12.5%) | 4.3% - 31.0% | 1 (4.2%) | 20 (83.3%) |
| reported_sms | real scam | 8470 | 7390 (87.2%) | 86.5% - 87.9% | 609 (7.2%) | 471 (5.6%) |
| reported_sms | real normal | 799 | 11 (1.4%) | 0.8% - 2.5% | 10 (1.2%) | 778 (97.4%) |
| reported_email | real scam | 1782 | 1751 (98.3%) | 97.5% - 98.8% | 22 (1.2%) | 9 (0.5%) |
| reported_email | real normal | 2255 | 11 (0.5%) | 0.3% - 0.9% | 25 (1.1%) | 2219 (98.4%) |
| uci_sms_spam | real scam | 546 | 508 (93.0%) | 90.6% - 94.9% | 33 (6.0%) | 5 (0.9%) |
| uci_sms_spam | real normal | 3839 | 6 (0.2%) | 0.1% - 0.3% | 79 (2.1%) | 3754 (97.8%) |
| synthetic_in | synthetic scam | 4567 | 4565 (100.0%) | 99.8% - 100.0% | 2 (0.0%) | 0 (0.0%) |
| synthetic_in | synthetic normal | 3451 | 10 (0.3%) | 0.2% - 0.5% | 3 (0.1%) | 3438 (99.6%) |
| ushaar_ai_written | synthetic scam | 2100 | 2081 (99.1%) | 98.6% - 99.4% | 14 (0.7%) | 5 (0.2%) |
| ushaar_ai_written | synthetic normal | 3544 | 36 (1.0%) | 0.7% - 1.4% | 50 (1.4%) | 3458 (97.6%) |
