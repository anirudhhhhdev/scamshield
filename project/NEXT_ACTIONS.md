# Next actions, in order

0. **P0** When the owner has fixed the database login ([BLOCKERS.md](BLOCKERS.md)): check `/api/health`, demo sign-in, save and delete a check.
1. **P1, when the owner has messages** Genuine Indian bank, courier and shop messages, with consent: measure false alarms
   (`cd backend && python -m ml.realworld eval --tag v2.3.0`), then retrain if needed.
2. **P1, when speakers can help** Let native speakers read the word lists in `backend/app/services/indic.py` and correct them. Write new test
   messages before changing a list, because `translated/test.csv` has now been scored.
3. **P1, when the owner adds a key** Confirm `/api/auth/features`, then test with the real service: a reset e-mail to the owner's own
   account, and Google's test page `http://testsafebrowsing.appspot.com/s/phishing.html` in the link checker.
4. **P4** Dependabot PRs #3 (GitHub Actions), #8 (npm, including major versions) and #11: bring up to date, run every suite, merge one by one.
   A new scikit-learn version means retraining, because a model should be loaded by the version that saved it.
