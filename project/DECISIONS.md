# Decisions

| Decision | Reason |
|---|---|
| The site calls `/api/*` on its own address; `frontend/vercel.json` forwards it to Render | One origin, simple browser security |
| `TRUSTED_PROXY_HOPS=4` | Measured on the live site; see `../docs/DEPLOYMENT.md` section 7 |
| The API stays up when the database is down, and reports `degraded` | Clear errors instead of a crash loop |
| No keep-alive pinger | Free Render hours are limited, so the first visit can be slow |
| `npm audit` stays in CI and packages get fixed | The check found real advisories |
| Memory files live in `project/`, `CLAUDE.md` at the root | Claude Code loads the root file automatically |
| These files link to `docs/` instead of copying it | One source for each fact |
| Train on public scam reports although some original licences could not be confirmed | The publisher declares CC BY 4.0; sources are credited, the data is not in the repository, and it can be removed |
| Accept more false alarms for far fewer missed scams (2.3.0) | A missed scam costs money; limits were set on validation data |
| Logistic regression stays | Random Forest and Gradient Boosting were worse on validation data |
