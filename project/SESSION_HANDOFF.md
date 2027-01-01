# Session handoff

Last updated: 2027-01-01. Check the real state before relying on this.

- **PROJECT NAME:** ScamShield
- **CURRENT DEVELOPMENT PHASE:** Finished; model 2.3.0 (PR #12) plus screenshot check, Indian languages and help page (PR #15)
- **FULL STATUS:** [../SCAMSHIELD_PROGRESS.md](../SCAMSHIELD_PROGRESS.md); findings in [../PROJECT_AUDIT.md](../PROJECT_AUDIT.md)
- **LAST TEST RESULTS:** [../TESTING_REPORT.md](../TESTING_REPORT.md)
- **CURRENT ERRORS:** None known. If `/api/health` says `degraded`, compare the password in Atlas with the one in `MONGO_URI` on Render first
- **GITHUB STATUS:** Branch `claude/sleepy-einstein-hh773f`; Dependabot PRs #3, #8 and #17 open
- **ENVIRONMENT VARIABLE STATUS:** Set on Render; `BREVO_API_KEY`, `EMAIL_FROM` and `SAFE_BROWSING_API_KEY` are not set
- **PENDING CONFIGURATIONS / BLOCKING ISSUES:** [BLOCKERS.md](BLOCKERS.md)
- **NEXT EXACT ACTION:** `curl -s https://scamshield-api-qtja.onrender.com/api/model | head -c 200` must show `2.3.0`, and the site's `/help` page must open. Then continue with
  [NEXT_ACTIONS.md](NEXT_ACTIONS.md).

Browser tests in a cloud session: `CHROMIUM_PATH=/opt/pw-browsers/chromium bash e2e/run_e2e.sh`.

In cloud sessions, `gh api repos/anirudhleetcode-max/scamshield/...` works; the new repository name is refused.
