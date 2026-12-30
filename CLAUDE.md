# ScamShield: instructions for Claude Code sessions

FastAPI + MongoDB + scikit-learn API (`backend/`), React + Vite site (`frontend/`), browser tests (`e2e/`),
ML results (`experiments/`). The owner is a beginner: explain changes in simple words.

## At the start of a session
1. Read `SCAMSHIELD_PROGRESS.md`, `PROJECT_AUDIT.md`, `project/SESSION_HANDOFF.md`, `project/NEXT_ACTIONS.md` and `project/BLOCKERS.md`;
   open the other `project/` files as needed.
2. Check the real state before trusting them: `git status`, current branch, recent commits, open PRs, CI on `main`, Render and Vercel deployments.
3. Resume the highest-priority unfinished task. Do not restart or recreate finished work, and do not ask for information written here.

## While working
- Priorities: P0 broken production, P1 essential features, P2 integration, P3 deployment checks, P4 performance/security, P5 polish.
- After each significant task: verify, update the matching `project/` files, commit, push, then take the next task.
- Before a session ends: refresh `SCAMSHIELD_PROGRESS.md`, `SESSION_HANDOFF.md`, `CURRENT_PROGRESS.md` and `NEXT_ACTIONS.md`, with exact commands.
- Do every step that access allows. Hand the owner only what truly needs them, and record it in `BLOCKERS.md`.

## Rules
- Merging to `main` redeploys the live API and site. Merge only with green CI, then check production.
- Never rewrite, squash or force-push existing history.
- Never invent or estimate a metric. README numbers come from saved output in `experiments/results/`. When re-measuring, keep old results and show before and after.
- Label synthetic or hand-written data as such.
- This repository is public: no secrets, credentials, personal data or sensitive security details in any file.
- Needs the owner's approval: paid services, deleting or overwriting production data, DNS or domain changes, repository visibility, new external accounts or keys.
- Never disable a security check or a test to make CI pass.
- No keep-alive pinger: Render's free hours are shared.

## Commands
See `project/TESTING_STATUS.md` (tests) and `project/DEPLOYMENT_STATUS.md` (hosting).
