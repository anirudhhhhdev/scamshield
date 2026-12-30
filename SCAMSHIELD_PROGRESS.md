# ScamShield progress

Read this file and [PROJECT_AUDIT.md](PROJECT_AUDIT.md) at the start of each session, then check `git status`, open pull requests and the
live site before going on.

- **Current stage:** 5 of 5, release of model 2.3.0
- **Last update:** 30 December 2026

## Completed

1. Audit of the whole project
2. Real scam data added, eight models compared, model 2.3.0 trained, new cut-offs, "uncertain" zone
3. E-mail address checks, security headers, checks survive a database outage
4. Clearer results with reasons and a disclaimer; key features and safety advice on the landing page; model page with whole-system results
5. Tests, cross-validation, data audit, accessibility audit, container test
6. README and all documents

## Files changed

`backend/app` (analyzer, community, emails, identifiers, privacy, main, routers), `backend/ml` (data loaders, audit, report, system_eval, fusion,
train), `backend/models/scamshield-2.3.0.*`, `backend/tests`, `frontend/src` (Landing, Model, Links, VerdictPanel, verdict), `frontend/vercel.json`,
`e2e`, `experiments`, `.github/workflows/ci.yml`, the documents.

## Tests

252 backend, 42 website and 5 browser tests pass. Details, including three accepted failures: [TESTING_REPORT.md](TESTING_REPORT.md).

## Known problems

- More false alarms on some normal messages than before; genuine Indian messages are needed to fix this.
- The API sleeps when idle, because the hosting is free.

## Deployment status

Pull request in progress; the live site still runs model 2.1.0 until it is merged.

## Next actions

1. Merge the pull request when all checks are green.
2. Check the live API (model 2.3.0, headers) and the live site; fill in section 6 of the testing report.
3. Owner items: [project/BLOCKERS.md](project/BLOCKERS.md).
