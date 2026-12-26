# Next actions, in order

1. **P1, when the owner adds a key** Confirm `/api/auth/features`, then test the feature with the real service: a reset e-mail to the
   owner's own account, and Google's test page `http://testsafebrowsing.appspot.com/s/phishing.html` in the link checker.
2. **P4** PR #3 (GitHub Actions versions): bring it up to date with `main`; merge if every job passes.
3. **P4** PR #8 (npm packages, including major versions of TypeScript, jsdom and jest-dom): run lint, build, tests, e2e and
   `frontend/scripts/a11y-audit.cjs`; split out any package that breaks.
4. **P4** PR #5 (scikit-learn 1.8.0 to 1.9.1): hold until the model is next retrained. On 2026-12-26 all 59 hand-written messages got
   identical predictions with both versions, but scikit-learn warns against loading a model saved by an older version.
