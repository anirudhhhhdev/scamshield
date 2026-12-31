# ScamShield progress

Read this file and [PROJECT_AUDIT.md](PROJECT_AUDIT.md) at the start of each session, then check `git status`, open pull requests and the
live site before going on.

- **Current stage:** finished; model 2.3.0 is live, with screenshot check, Indian languages and help page
- **Last update:** 31 December 2026

## Completed

1. Audit of the whole project
2. Real scam data added, eight models compared, model 2.3.0 trained, new cut-offs, "uncertain" zone
3. E-mail address checks, security headers, checks survive a database outage
4. Clearer results with reasons and a disclaimer; key features and safety advice on the landing page; model page with whole-system results
5. Tests, cross-validation, data audit, accessibility audit, container test
6. README and all documents
7. Screenshot check, word lists for eleven Indian languages, help page with a complaint text (31 December)

## Files changed

`backend/app` (analyzer, community, emails, identifiers, privacy, main, routers), `backend/ml` (data loaders, audit, report, system_eval, fusion,
train), `backend/models/scamshield-2.3.0.*`, `backend/tests`, `frontend/src` (Landing, Model, Links, VerdictPanel, verdict), `frontend/vercel.json`,
`e2e`, `experiments`, `.github/workflows/ci.yml`, the documents.

## Tests

281 backend, 55 website and 8 browser tests pass. Details, including four accepted failures: [TESTING_REPORT.md](TESTING_REPORT.md).

## Known problems

- **Open since 31 December 2026:** the live database refuses the API's login, so accounts, history, reports and the demo do not work. The owner must
  match the password in Atlas and on Render ([project/BLOCKERS.md](project/BLOCKERS.md)). Message checks still work.
- More false alarms on some normal messages than before; genuine Indian messages are needed to fix this.
- The word lists for Indian languages miss scams that use other words, and no native speaker has checked them.
- The screenshot reader misreads small or blurred pictures, mostly links.
- The API sleeps when idle, because the hosting is free.

## Deployment status

Model 2.3.0 is live since 30 December 2026 (pull request 12); screenshot check, Indian languages and help page since 31 December (pull request 15, commit `68c9574`): site on Vercel, API with model 2.3.0 on Render, database on MongoDB Atlas.
Live checks: section 6 of [TESTING_REPORT.md](TESTING_REPORT.md).

## Next actions

1. Owner items: [project/BLOCKERS.md](project/BLOCKERS.md).
2. Collect genuine Indian messages with consent and lower the false alarms.
3. Dependabot updates: [project/NEXT_ACTIONS.md](project/NEXT_ACTIONS.md).

## Final checklist

- [x] Existing project preserved, all parts audited, missing parts identified
- [x] ML pipeline, text processing, training, evaluation, prediction and explanations work
- [x] Website and API work together, also on a phone-size screen
- [x] Security reviewed, no secrets committed
- [x] Automated tests run, bugs fixed
- [x] README, technical documents and deployment settings complete
- [x] Only free services used
- [x] Final project tested live (the Model page by hand, because Vercel's bot check stops automated browsers)
