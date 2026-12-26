# API

Interactive docs: `http://127.0.0.1:8001/docs` (OpenAPI).

Errors come back as `{"detail": ..., "status": code}`. Routes marked *guest* work without signing in; everything else needs `Authorization: Bearer <token>`.
Rate-limited routes return **429** with a `Retry-After` header. A database outage returns **503** (`Retry-After: 30`); **401** means only a missing/invalid/revoked token.

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/auth/register` | Create account (5/hour per IP). Password 8+ characters and at most 72 bytes. |
| POST | `/api/auth/login` | JWT. Failed logins are limited per (email, IP) and slowed down per email. |
| POST | `/api/auth/demo` | *guest* One-click sign-in to the shared demo account (30/hour per IP); re-seeds stale demo data in the background |
| GET | `/api/auth/me` | Current user (`is_demo`) |
| DELETE | `/api/auth/me` | Delete account and all its data. Body `{password, confirm: "DELETE"}` |
| GET | `/api/auth/me/export` | Download everything stored about the account (JSON) |
| POST | `/api/auth/change-password` | Returns a new token; all older tokens stop working |
| POST | `/api/auth/logout-all` | Revoke every token of this account |
| GET | `/api/auth/features` | *guest* `{password_reset, safe_browsing}`: which optional features have their keys |
| POST | `/api/auth/forgot-password` | *guest* `{email}`. Always 202 with the same text, whether or not the account exists; 503 while the feature is off. 10/hour per IP, 3 e-mails/hour per address |
| POST | `/api/auth/reset-password` | *guest* `{token, new_password}`. 204, and all older tokens stop working; 400 if the link expired or was used |
| POST | `/api/check/analyze` | *guest* (20/min, 300/day per IP; signed in: 60/min per user) Analyse `{text, sender?}` without saving. Returns score, verdict, **status**, **abstain_reasons**, **scam_probability**, **confidence_level**, thresholds, spans, flags, identifiers, advice. |
| POST | `/api/checks` | Analyse and save (OTPs / account numbers masked before saving; deleted after 90 days) |
| DELETE | `/api/checks` | Delete all my saved checks |
| GET | `/api/checks?limit&cursor&verdict&category&q` | Paginated history |
| GET / DELETE | `/api/checks/{id}` | Owner-only detail / delete |
| POST | `/api/lookup` | *guest* Phone / UPI ID / URL / `upi://` link check with a community report summary |
| POST / GET | `/api/reports` | Create a report (409 on duplicate; 10/day per user) / list my reports |
| DELETE | `/api/reports/{id}` | Withdraw a report |
| GET | `/api/reports/top` | Most-reported links and UPI IDs (only reports that count: 3+ reporters, accounts older than 24 h, not demo) |
| GET | `/api/insights?days=30` | Dashboard aggregation |
| GET | `/api/model` | *guest* Model card of the loaded artifact |
| GET | `/api/health` | *guest* `{"status": "ok" \| "degraded"}`; details only in development or for an admin |
| POST | `/api/admin/moderation` | Admin only (`ADMIN_EMAILS`): hide / unhide a reported identifier |
| GET | `/api/admin/ip-debug` | Admin only: shows the forwarded-for chain and the IP the app picked (for setting `TRUSTED_PROXY_HOPS`) |
