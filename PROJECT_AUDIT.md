# Project audit

Audit date: 30 December 2026, commit `1142932` (model 2.1.0, the version live at that time).
The "Status" column is what the audit found **before** this round of work. The last column says what was done about it.
An older audit of the first version is in [docs/AUDIT.md](docs/AUDIT.md).

## Summary table

| Component | Current Status | Problems | Required Improvements | Result (model 2.3.0) |
|---|---|---|---|---|
| Frontend | PARTIALLY COMPLETED | No feature or safety sections on the landing page; reasons hidden in "Technical details"; "Safe" sounded like a promise; no disclaimer | Clearer result words, visible reasons, disclaimer, new sections | Done |
| Backend | PARTIALLY COMPLETED | `billing@paypa1-support.com` was read as a UPI ID; no security headers; a message with a link got an error when the database was down | E-mail checker, headers, survive a database outage | Done |
| ML Model | NEEDS OPTIMIZATION | The live system flagged only **35%** of real reported scam SMS (331 of 941) and called 37% of them safe | Train on real reported scams, choose new cut-offs | Done: 86% flagged, 8% called safe |
| NLP Pipeline | PARTIALLY COMPLETED | Links, UPI IDs and phone numbers were extracted, e-mail addresses were not | E-mail extraction and checks | Done |
| Dataset | NEEDS OPTIMIZATION | Indian messages were all synthetic, real SMS were from 2011 | Find legal, free, real scam data; report missing values, duplicates and overlap | Done; genuine Indian messages are still rare |
| Prediction API | COMPLETED | None blocking. Limits, validation and errors existed | Keep | Kept, plus thresholds for the "uncertain" zone |
| Explainability | PARTIALLY COMPLETED | Correct, but hard to find on the page | Show the reasons and words next to the verdict, and say they are not proof | Done |
| Testing | PARTIALLY COMPLETED | No whole-system score on real scams, no cross-validation or error ranges for the shipped model | Add both, plus phone-size and header tests | Done, see [TESTING_REPORT.md](TESTING_REPORT.md) |
| Deployment | COMPLETED | None blocking. Free hosting sleeps when idle | Verify again after the new model | See [SCAMSHIELD_PROGRESS.md](SCAMSHIELD_PROGRESS.md) |
| Documentation | PARTIALLY COMPLETED | No architecture diagrams, technical reference, testing report or audit table; some numbers were out of date | Write them | Done |

## Questions the audit had to answer

- **What was finished?** Rules with negation ("never share your OTP"), calibrated probability, "can't tell" answers, word highlights,
  history with masking and automatic deletion, community reports, insights, model page, accounts, rate limits, live deployment.
- **What was partly done?** See the table.
- **What was missing?** E-mail address checks; Random Forest and Gradient Boosting comparison; tests on real scam reports; error ranges;
  security headers; a Python package vulnerability check in CI; five documents.
- **What was broken?** The e-mail/UPI mix-up and the database-outage error. Nothing stopped the app from running or deploying.
- **What was overcomplicated?** Nothing worth removing. DistilBERT was tried earlier and is research code only.
- **What was built but not connected?** Password reset by e-mail and Google Safe Browsing: both work with test stand-ins and stay off
  until the owner adds free keys.

## Roadmap from the findings

1. Measure the live model on real reported scams (done; this showed the main problem).
2. Add real data, compare models, retrain, choose cut-offs on validation data only (done).
3. Fix e-mail extraction and outage handling (done).
4. Improve the result page, landing page and security headers (done).
5. Write the documents, merge, and check the live site (tracked in [SCAMSHIELD_PROGRESS.md](SCAMSHIELD_PROGRESS.md)).
6. Later: genuine Indian bank, courier and shop messages collected with consent, to reduce false alarms.
