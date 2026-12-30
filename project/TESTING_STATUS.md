# Testing status

Latest full run and results: [../TESTING_REPORT.md](../TESTING_REPORT.md) (2026-12-30).

| Check | Command |
|---|---|
| Backend lint | `cd backend && ruff check .` |
| Backend tests (MongoDB on port 27017) | `cd backend && ENV=test python -m pytest -q -p no:logging` |
| Package security | `cd frontend && npm audit --audit-level=high`; `cd backend && pip-audit -r requirements.txt --no-deps --disable-pip` |
| Frontend lint and tests | `cd frontend && npx oxlint --deny-warnings && npm test` |
| Build and browser journey | `bash e2e/run_e2e.sh` |
| Accessibility (app running, axe-core installed) | `cd frontend && node scripts/a11y-audit.cjs` |

Live site, 2026-12-26: digital-arrest message gave Scam, HDFC OTP message gave Safe, demo login worked, and the account,
history, insights, model and reports endpoints returned 200.

After PR #9: the home page checks, reset pages, demo login, Check, Links, Reports, History and Account pages opened on the live
site, and the insights, model, account, checks and reports endpoints returned 200 from the API.

Occasional 403s in automated browser checks come from Vercel's Security Checkpoint ("Failed to verify your browser"), not from
the app. It also blocked parts of the Insights and Model pages in the last run. Do not disable or work around it: keep live
browser checks few and slow, and use the API address for endpoint checks.

For MongoDB in a cloud session: start `dockerd`, then `docker run -d --name mongo -p 27017:27017 mongo:8`.
