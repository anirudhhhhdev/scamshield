# The "own place" rule, model 2.3.0

false_alarm_messages: 40 messages written by hand for this project, not real. Other sets: training and validation parts.

## Without the rule

| set | data | messages | flagged | 95% range | can't tell | called safe |
|---|---|---|---|---|---|---|
| false_alarm_messages | hand-written scam | 16 | 15 (93.8%) | 71.7% - 98.9% | 0 (0.0%) | 1 (6.2%) |
| false_alarm_messages | hand-written normal | 24 | 4 (16.7%) | 6.7% - 35.9% | 0 (0.0%) | 20 (83.3%) |
| reported_sms | real scam | 8470 | 7408 (87.5%) | 86.7% - 88.1% | 591 (7.0%) | 471 (5.6%) |
| reported_sms | real normal | 799 | 11 (1.4%) | 0.8% - 2.5% | 10 (1.2%) | 778 (97.4%) |

## With the rule

| set | data | messages | flagged | 95% range | can't tell | called safe |
|---|---|---|---|---|---|---|
| false_alarm_messages | hand-written scam | 16 | 15 (93.8%) | 71.7% - 98.9% | 0 (0.0%) | 1 (6.2%) |
| false_alarm_messages | hand-written normal | 24 | 3 (12.5%) | 4.3% - 31.0% | 1 (4.2%) | 20 (83.3%) |
| reported_sms | real scam | 8470 | 7390 (87.2%) | 86.5% - 87.9% | 609 (7.2%) | 471 (5.6%) |
| reported_sms | real normal | 799 | 11 (1.4%) | 0.8% - 2.5% | 10 (1.2%) | 778 (97.4%) |
