# Current progress

Last updated: 2026-12-26

- Phases 1-4 are merged and live.
- CI on `main` failed at `npm audit` after PR #2 and PR #6: new advisories for `es-toolkit` (GHSA-mc5p-3gj7-h877) and `parse5`
  (GHSA-wp8c-jm64-5g84). Fixed with `npm audit fix`, lock file only: es-toolkit 1.52.0 to 1.54.0, parse5 8.0.1 to 8.1.1.
- PR #7 with that fix is merged, and Vercel built the merge by itself.
- Password reset by e-mail (`mailer.py`, `ForgotPassword.tsx`, `ResetPassword.tsx`) and Safe Browsing (`safebrowsing.py`) are built.
  They were tested with stand-ins for Brevo and Google, never with the real services.
- `CLAUDE.md` and these project memory files were added.
