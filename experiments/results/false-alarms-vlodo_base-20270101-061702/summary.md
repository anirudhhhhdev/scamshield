# The "own place" rule, model lodo_base

false_alarm_messages: 40 messages written by hand for this project, not real. Other sets: training and validation parts.

## Without the rule

| set | data | messages | flagged | 95% range | can't tell | called safe |
|---|---|---|---|---|---|---|
| false_alarm_messages | hand-written scam | 16 | 14 (87.5%) | 64.0% - 96.5% | 1 (6.2%) | 1 (6.2%) |
| false_alarm_messages | hand-written normal | 24 | 4 (16.7%) | 6.7% - 35.9% | 7 (29.2%) | 13 (54.2%) |
| ushaar_ai_written | synthetic scam | 2100 | 2019 (96.1%) | 95.2% - 96.9% | 63 (3.0%) | 18 (0.9%) |
| ushaar_ai_written | synthetic normal | 3544 | 973 (27.5%) | 26.0% - 28.9% | 983 (27.7%) | 1588 (44.8%) |

## With the rule

| set | data | messages | flagged | 95% range | can't tell | called safe |
|---|---|---|---|---|---|---|
| false_alarm_messages | hand-written scam | 16 | 14 (87.5%) | 64.0% - 96.5% | 1 (6.2%) | 1 (6.2%) |
| false_alarm_messages | hand-written normal | 24 | 3 (12.5%) | 4.3% - 31.0% | 8 (33.3%) | 13 (54.2%) |
| ushaar_ai_written | synthetic scam | 2100 | 2019 (96.1%) | 95.2% - 96.9% | 63 (3.0%) | 18 (0.9%) |
| ushaar_ai_written | synthetic normal | 3544 | 951 (26.8%) | 25.4% - 28.3% | 1005 (28.4%) | 1588 (44.8%) |
