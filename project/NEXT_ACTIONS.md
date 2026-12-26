# Next actions, in order

1. **P3** After the CI repair is merged: confirm `main` CI is green including `e2e`, that Vercel built the merge commit by itself
   (first Git build since its Root Directory was set to `frontend`), and run the checks in `../docs/DEPLOYMENT.md` section 6.
2. **P4** PR #3 (GitHub Actions versions): bring it up to date with `main`; merge if every job passes.
3. **P4** PR #5 (Python packages): scikit-learn 1.8.0 to 1.9.1. The shipped model was saved with 1.8, so compare predictions
   before and after, and run `python -m pytest -q`. If they differ, retrain and record before and after.
4. **P4** PR #4 (14 npm packages, including major versions of TypeScript, jsdom and jest-dom): run lint, build, tests, e2e and
   `frontend/scripts/a11y-audit.cjs`; split out any package that breaks.
