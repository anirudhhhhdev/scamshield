# Next actions, in order

1. **P0** Finish the release of 2.3.0 if it is not live yet: merge with green CI, check the API and the site, fill in section 6 of
   [../TESTING_REPORT.md](../TESTING_REPORT.md).
2. **P1, when the owner has messages** Genuine Indian bank, courier and shop messages, with consent: measure false alarms
   (`cd backend && python -m ml.realworld eval --tag v2.3.0`), then retrain if needed.
3. **P1, when the owner adds a key** Confirm `/api/auth/features`, then test with the real service: a reset e-mail to the owner's own
   account, and Google's test page `http://testsafebrowsing.appspot.com/s/phishing.html` in the link checker.
4. **P4** Dependabot PRs #3 (GitHub Actions), #8 (npm, including major versions) and #11: bring up to date, run every suite, merge one by one.
   A new scikit-learn version means retraining, because a model should be loaded by the version that saved it.
