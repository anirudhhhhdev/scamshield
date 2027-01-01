# Attempts to lower false alarms that were not released (1 January 2027)

All counts are on validation messages, made with the small scripts in this folder.

## Flagged messages with no warning sign (model 2.3.0)

This was run again after the "own place" rule was added, which moved one reported SMS to uncertain: 494 + 58 = 552 here, 553 before the rule.

```
reported_sms       scam   n=942 Scam=733 Susp=62 | no-flag: Scam=494 Susp=58 | no-flag,no-ident flagged=499
reported_sms       normal n=95 Scam=4 Susp=6 | no-flag: Scam=4 Susp=6 | no-flag,no-ident flagged=9
reported_email     scam   n=198 Scam=183 Susp=7 | no-flag: Scam=92 Susp=6 | no-flag,no-ident flagged=66
reported_email     normal n=251 Scam=0 Susp=3 | no-flag: Scam=0 Susp=1 | no-flag,no-ident flagged=1
uci_sms_spam       scam   n=97 Scam=81 Susp=4 | no-flag: Scam=65 Susp=4 | no-flag,no-ident flagged=31
uci_sms_spam       normal n=677 Scam=2 Susp=1 | no-flag: Scam=2 Susp=1 | no-flag,no-ident flagged=3
synthetic_in       scam   n=932 Scam=914 Susp=17 | no-flag: Scam=2 Susp=0 | no-flag,no-ident flagged=0
synthetic_in       normal n=562 Scam=0 Susp=3 | no-flag: Scam=0 Susp=0 | no-flag,no-ident flagged=0
ushaar_ai_written  scam   n=203 Scam=190 Susp=10 | no-flag: Scam=23 Susp=4 | no-flag,no-ident flagged=12
ushaar_ai_written  normal n=360 Scam=5 Susp=5 | no-flag: Scam=3 Susp=1 | no-flag,no-ident flagged=4
```

## Rule "no way to respond": share flagged before -> after

```
== A no flags
reported_sms      scam   796/942 84.5% -> 80.5% (38 moved)
reported_sms      normal 10/95 10.5% -> 9.5% (1 moved)
reported_email    scam   190/198 96.0% -> 94.9% (2 moved)
reported_email    normal 3/251 1.2% -> 1.2% (0 moved)
uci_sms_spam      scam   85/97 87.6% -> 85.6% (2 moved)
uci_sms_spam      normal 3/677 0.4% -> 0.3% (1 moved)
synthetic_in      scam   931/932 99.9% -> 99.9% (0 moved)
synthetic_in      normal 3/562 0.5% -> 0.5% (0 moved)
ushaar_ai_written scam   200/203 98.5% -> 98.5% (0 moved)
ushaar_ai_written normal 10/360 2.8% -> 2.8% (0 moved)
```

## Second 2.4.0 candidate (new messages in training only)

Raw output. The three header lines and the three look-alike lines were printed by parallel programs, so their order need not match.

```
2.3.0 {'uncertain_score': 37, 'suspicious_score': 64, 'scam_score': 81}
2.4.0 {'uncertain_score': 34, 'suspicious_score': 70, 'scam_score': 81}
models 2.3.0 {'uncertain_score': 37, 'suspicious_score': 64, 'scam_score': 81}
second candidate: 2.4.0 {'uncertain_score': 37, 'suspicious_score': 65, 'scam_score': 84}
models 2.4.0 {'uncertain_score': 34, 'suspicious_score': 70, 'scam_score': 81}
  unseen look-alike templates: {'scam': (17, 7, 6, 'of', 30), 'normal': (27, 10, 106, 'of', 143)}
  unseen look-alike templates: {'scam': (21, 6, 3, 'of', 30), 'normal': (27, 24, 92, 'of', 143)}
  unseen look-alike templates: {'scam': (25, 4, 1, 'of', 30), 'normal': (14, 24, 105, 'of', 143)}
2.4.0 {'uncertain_score': 37, 'suspicious_score': 65, 'scam_score': 84}
   reported_sms scam: flagged 84.8% (Scam 76.1%) unsure 7.8% safe 7.4% | normal: flagged 11.6% (Scam 6.3%) unsure 6.3% safe 82.1% |
   reported_email scam: flagged 94.4% (Scam 92.4%) unsure 4.0% safe 1.5% | normal: flagged 0.8% (Scam 0.0%) unsure 2.0% safe 97.2% |
   uci_sms_spam scam: flagged 87.6% (Scam 82.5%) unsure 7.2% safe 5.1% | normal: flagged 0.4% (Scam 0.1%) unsure 2.1% safe 97.5% |
   synthetic_in scam: flagged 100.0% (Scam 99.4%) unsure 0.0% safe 0.0% | normal: flagged 0.5% (Scam 0.0%) unsure 0.5% safe 98.9% |
fusion-v2.4.0-20270101-061410
lookalike-pairs-train-v2.4.0-20270101-061232
system-val-v2.3.0-20270101-061218
system-val-v2.4.0-20270101-061218
```
