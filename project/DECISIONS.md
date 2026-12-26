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
