# Deployment status

Last checked: 2026-12-26

| Part | Details | State |
|---|---|---|
| GitHub | `anirudhhhhdev/scamshield` (old name `anirudhleetcode-max/scamshield` redirects), production branch `main` | Public |
| Site | Vercel project `prj_gfPKdIBzOgKsfK1s4unyhfWmn13U`, Root Directory `frontend`, https://scamshield-anirudh-ed2c.vercel.app | Live, 46fe6ad |
| API | Render service `srv-dalfpsek1f9s7383jv4g`, Docker, root `backend`, https://scamshield-api-qtja.onrender.com | Live, 46fe6ad |
| Database | MongoDB Atlas free tier | Connected |

- Both hosts are set to deploy when `main` changes. Vercel's automatic build has not been seen to succeed yet since its
  Root Directory was fixed; the live build was started by hand.
- Render variable names: `ENV`, `MONGO_URI`, `MONGO_DB`, `JWT_SECRET`, `CORS_ORIGINS`, `ADMIN_EMAILS`, `TRUSTED_PROXY_HOPS`.
  Values are only on Render. All options: `../backend/.env.example`.
- The API sleeps when idle: a cold start took about 29 s, and health says `degraded` for a short time until the database connects.
- Set-up steps and troubleshooting: `../docs/DEPLOYMENT.md`.
