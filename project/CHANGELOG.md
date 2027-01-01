# Changelog

- **2027-01-01** The link checker answers "This does not look like a link" for ordinary words instead of "No issues found"; the advice line on "Likely legitimate" results is readable again.
- **2027-01-01** Fewer false alarms: a message that only sends you to your own branch or the official app is "Uncertain", not a scam. Retraining (2.4.0) was tried and rejected.
- **2027-01-01** The owner corrected the database password; sign-in, history and reports work again after an outage since 31 December.
- **2026-12-31** PR #15: check a screenshot (read in the browser), word lists for eleven Indian languages, help page for victims; a genuine Hindi "do not share your OTP" is no longer flagged.
- **2026-12-30** Model 2.3.0 trained on real reported scams; e-mail address checks; clearer results; security headers; checks survive a database outage; new documents.
- **2026-12-26** PR #9: built password reset by e-mail (A10) and Google Safe Browsing checks (B8); both are off until their keys are set.
- **2026-12-26** PR #7: fixed two vulnerable frontend packages that stopped CI; added project memory.
- **2026-12-23** Vercel Root Directory set to `frontend`; site deployed from `main`; proxy hops measured and set to 4.
- **2026-12-23** PR #6: accessibility fixes, audit script, deployment troubleshooting.
- **2026-12-23** PR #2: clean-up and improvement brief, model 2.1.0.
- **2026-11-26** PR #1: ML and NLP work.
