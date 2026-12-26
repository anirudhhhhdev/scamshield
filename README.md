# ScamShield

[![CI](https://github.com/anirudhhhhdev/scamshield/actions/workflows/ci.yml/badge.svg)](https://github.com/anirudhhhhdev/scamshield/actions/workflows/ci.yml)

**Paste a suspicious Indian SMS or WhatsApp message, UPI ID or link, and see whether it looks like a scam, why, and what to do.**

- **Live app:** https://scamshield-anirudh-ed2c.vercel.app. No sign-up is needed; *Try the demo* signs you in to a sample account.
- **API health:** https://scamshield-api-qtja.onrender.com/api/health. This runs on a free server, so the first request after 15 idle minutes can take about a minute.

![Result for a fake KYC message: verdict Scam, the reason, what to do, highlighted words](docs/screenshots/check-scam.png)

## What it does

- Gives a verdict: **Safe**, **Suspicious** or **Scam**. If it is unsure, it says so honestly: **"We can't tell. Treat it with caution"**. Each verdict comes with one reason and what to do (don't click, never share an OTP, call **1930** if you lost money).
- Highlights the words that drove the result, shows a red-flag checklist and guesses the scam type (14 types).
- Checks UPI IDs, `upi://` payment links and web links: look-alike domains, unknown UPI handles and link shorteners.
- With an account, you also get:
  - a history (OTPs are masked and checks are deleted after 90 days)
  - community reports
  - insights
  - export or deletion of your data
- Installs as an app (PWA). On a phone, share a message from the share menu straight into ScamShield.

## How it works (short)

1. **Rules.** Hand-written checks for things scammers do: asking for an OTP or PIN, a UPI collect request, threats, a look-alike link. They understand negation ("never share your OTP"), including Hinglish.
2. **Model.** TF-IDF word and character n-grams with a calibrated logistic regression. Training data: real English SMS spam (UCI) plus **synthetic** Indian scam messages made from templates.
3. **Combiner.** A small logistic regression, fitted on validation data, turns the model's probability and the rule flags into a 0–100 score. A community report counts only once 3 or more accounts, each older than 24 hours, have reported it.
4. **Safety floor and abstention.** A message that asks for an OTP or PIN is never called "Safe". When the model is unsure and nothing else points either way, the app says it can't tell.

For the full explanation, the file behind each step and 34 interview questions, see **[docs/HOW_IT_WORKS.md](docs/HOW_IT_WORKS.md)**.

## Results (honest version)

| What is measured | v2.0.0 (before) | v2.1.0 (after) | Source |
|---|---|---|---|
| Hand-written test messages, **holdout** (24, scored once) | 17/24 | **22/24** | [before](experiments/results/regression-baseline-v2.0.0-20261219-191142/summary.md) · [after](experiments/results/regression-final-v2.1.0-20261220-130505/summary.md) |
| Hand-written test messages, dev (35, used while fixing) | 17/35 | 30/35 | same two files |
| Real UCI SMS test (774), model F1 | 0.973 | 0.979 | [before](experiments/results/combined-train-v2.0.0-20260916-132846/) · [after](experiments/results/combined-buckets-train-v2.1.0-20261220-123754/) |
| Real UCI SMS test, whole system, share of spam flagged | 0.948 | **0.906 (worse)** | [before](experiments/results/combined-train-v2.0.0-20260916-132846/) · [after](experiments/results/fusion-v2.1.0-20261220-124028/summary.md) |
| Real email-style spam (8,389, out-of-domain), model ROC-AUC | 0.446 | 0.460 | same as the F1 row |

- **The hand-written test messages are not real messages.** I wrote them myself, scam and legit, in English and Hinglish. The holdout set was written before any fix and never used for tuning.
- **The Indian training data is synthetic.** No real Indian messages have been evaluated yet. A consent-based tool for collecting some is in [backend/data/realworld](backend/data/realworld/README.md).
- **The new learned combiner** did better on validation but **caught less real SMS spam**, which is why one row says "worse". [docs/RESULTS.md](docs/RESULTS.md) has every number and trade-off.

## Run it locally (Windows PowerShell)

You need:
- Python 3.11
- Node 20+
- MongoDB on `mongodb://127.0.0.1:27017`, either MongoDB Community Server or `docker run -d -p 27017:27017 mongo:8`

```powershell
git clone https://github.com/anirudhhhhdev/scamshield.git
cd scamshield\backend
python -m venv .venv; .venv\Scripts\activate
pip install -r requirements-dev.txt
copy .env.example .env
python -m scripts.seed                       # optional: demo account with sample data
uvicorn app.main:app --port 8001 --reload    # API docs: http://127.0.0.1:8001/docs
```

In a second terminal:

```powershell
cd scamshield\frontend
npm ci
npm run dev                                   # http://localhost:5173
```

On macOS or Linux, use `source .venv/bin/activate` and `cp .env.example .env`. Testing and training are [further down](#testing).

## Limitations

- Not yet evaluated on real Indian messages. The scam-type labels are trained only on synthetic data.
- The learned combiner caught less spam on real UCI SMS (0.948 → 0.906) and on email-style spam.
- 7 of the 33 hand-written legit bank/UPI alerts get "We can't tell" instead of Safe. None of them is called Scam.
- Handles English and romanised Hindi. Devanagari is covered only by a few rules. It does poorly on email-style text.
- The lists of official domains and UPI handles are incomplete and maintained by hand.

More detail: [docs/HOW_IT_WORKS.md](docs/HOW_IT_WORKS.md) ("Known weaknesses").

---

## Documentation

| Doc | Contents |
|---|---|
| [docs/HOW_IT_WORKS.md](docs/HOW_IT_WORKS.md) | how a request flows, each technique and its file, evaluation, security design, weaknesses, interview Q&A |
| [docs/RESULTS.md](docs/RESULTS.md) | all metrics: v2.1.0, and the earlier v2.0.0 experiments (baselines, calibration, cross-validation, DistilBERT), each linked to its run |
| [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) | Vercel, Render, Atlas (least-privilege user), proxy setting, health checks |
| [docs/API.md](docs/API.md) | every endpoint, its limits and its error codes |
| [backend/data/realworld/README.md](backend/data/realworld/README.md) | consent rules and the tool for collecting real messages |
| [experiments/README.md](experiments/README.md) | experiment runner and what each run folder holds |

## Tech stack

| Layer | Choice |
|---|---|
| Frontend | React 19, TypeScript, Vite, react-router, recharts, plain CSS; PWA (manifest + app-shell service worker) |
| Backend | FastAPI, Pydantic v2, Motor (MongoDB), PyJWT, bcrypt, cachetools, tldextract |
| ML | scikit-learn (TF-IDF, LogisticRegression, CalibratedClassifierCV), numpy, joblib |
| Tests and CI | pytest; vitest with Testing Library; Playwright e2e; GitHub Actions running ruff, oxlint, npm audit and a Docker build; Dependabot |

## Project structure

```
backend/
  app/            FastAPI app: auth, security, rate limits, body limit, database, main
    routers/      check, lookup, reports, insights, admin
    services/     analyzer, classifier, rules, urls, upi, identifiers, community, privacy, demo
  ml/             preprocess, features, models, train, evaluate, fusion, regression, realworld, data/
  models/         scamshield-2.1.0.joblib + .card.json (shipped); 2.0.0 (previous)
  tests/          pytest suite; tests/data/handwritten_messages.jsonl (hand-written dev + holdout)
experiments/      configs/, run.py, results/<run>/ (every number in the docs comes from here)
frontend/src/     pages/, components/, lib/
frontend/scripts/ make-images.cjs (icons, social image), screenshots.cjs (screenshots + 375 px check)
e2e/              Playwright journey
docs/             HOW_IT_WORKS, RESULTS, DEPLOYMENT, API, screenshots/
```

## Testing

```powershell
cd backend;  python -m pytest -q        # 219 tests; needs MongoDB running
ruff check .
cd ..\frontend; npm test                # 36 tests
npx oxlint; npm run build
```

End-to-end. This needs bash (for example Git Bash) and a one-time `python -m playwright install chromium`:

```bash
PYTHON=python bash e2e/run_e2e.sh
```

Accessibility (axe-core, WCAG 2.1 A and AA rules, every page at desktop and phone width). With the app running and `npm run build; npx vite preview` in `frontend`:

```powershell
npm i --no-save axe-core@4.10.2
node scripts/a11y-audit.cjs
```

To score the hand-written messages, run `cd backend; python -m ml.regression --tag mytag --split dev`. Use `--split holdout` only for a final, one-time check.

## Training

```powershell
cd backend
python -m ml.data.registry        # downloads UCI + all-scam-spam, generates synthetic data, writes data/manifest.json
python -m ml.train                # trains v2.1.0 from experiments/configs/combined-buckets.json (about 20 s)
python -m ml.fusion               # compares noisy-OR with the learned combiner; --save writes the choice into the model card
```

Training:
- fits on the train split only
- picks every threshold on the validation split
- scores the test sets once
- writes the model file, its model card and a run folder in `experiments/results/`

## Screenshots

| Insights (demo account, generated sample data) | UPI checker | Phone (375 px) |
|---|---|---|
| ![Insights](docs/screenshots/insights.png) | ![UPI checker](docs/screenshots/upi-checker.png) | ![Phone](docs/screenshots/mobile-check.png) |

Made from the real app with `node frontend/scripts/screenshots.cjs`.

## Privacy

- Guest checks are not saved.
- Saved checks are masked and deleted after 90 days.
- Password reset by email and Google Safe Browsing link checks are built, but stay off until the server has a key for them ([docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)).

The full policy is on the [privacy page](https://scamshield-anirudh-ed2c.vercel.app/privacy).

## License

MIT. See [LICENSE](LICENSE).

Dataset licences:
- UCI SMS Spam Collection: CC BY 4.0
- all-scam-spam: Apache-2.0

Neither dataset is redistributed in this repo.
