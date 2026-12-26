# Testing status

Last full local run: 2026-12-26, on the password reset and Safe Browsing work.

| Check | Command | Result |
|---|---|---|
| Backend lint | `cd backend && ruff check .` | Clean |
| Backend tests (MongoDB on port 27017) | `cd backend && ENV=test python -m pytest -q -p no:logging` | 219 passed |
| Package security | `cd frontend && npm audit --audit-level=high` | 0 vulnerabilities |
| Frontend lint | `cd frontend && npx oxlint --deny-warnings` | Clean |
| Frontend tests | `cd frontend && npm test` | 36 passed |
| Build and browser journey | `bash e2e/run_e2e.sh` | 3 passed |
| Accessibility | `frontend/scripts/a11y-audit.cjs` | 0 violations |

Live site, 2026-12-26: digital-arrest message gave Scam, HDFC OTP message gave Safe, demo login worked, and the account,
history, insights, model and reports endpoints returned 200.

After PR #9: the home page checks, reset pages, demo login, Check, Links, Reports, History and Account pages opened on the live
site, and the insights, model, account, checks and reports endpoints returned 200 from the API.

Occasional 403s in automated browser checks come from Vercel's Security Checkpoint ("Failed to verify your browser"), not from
the app. It also blocked parts of the Insights and Model pages in the last run. Do not disable or work around it: keep live
browser checks few and slow, and use the API address for endpoint checks.

For MongoDB in a cloud session: start `dockerd`, then `docker run -d --name mongo -p 27017:27017 mongo:8`.
