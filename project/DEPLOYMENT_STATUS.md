# Deployment status

Last checked: 2026-12-26 (model 2.1.0)

| Part | Details | State |
|---|---|---|
| GitHub | `anirudhhhhdev/scamshield` (old name `anirudhleetcode-max/scamshield` redirects), production branch `main` | Public |
| Site | Vercel project `prj_gfPKdIBzOgKsfK1s4unyhfWmn13U`, Root Directory `frontend`, https://scamshield-anirudh-ed2c.vercel.app | Live, latest `main` |
| API | Render service `srv-dalfpsek1f9s7383jv4g`, Docker, root `backend`, https://scamshield-api-qtja.onrender.com | Live, latest `main` that touched `backend/` |
| Database | MongoDB Atlas free tier | Connected |

- Both hosts deploy when `main` changes. Render skips commits that do not touch `backend/`.
- Render variable names: `ENV`, `MONGO_URI`, `MONGO_DB`, `JWT_SECRET`, `CORS_ORIGINS`, `ADMIN_EMAILS`, `TRUSTED_PROXY_HOPS`.
  Optional, for features that are off: `BREVO_API_KEY`, `EMAIL_FROM`, `SITE_URL`, `SAFE_BROWSING_API_KEY`. Values are only on Render. All options: `../backend/.env.example`.
- The API sleeps when idle: a cold start took about 29 s, and health says `degraded` for a short time until the database connects.
- Set-up steps and troubleshooting: `../docs/DEPLOYMENT.md`.
