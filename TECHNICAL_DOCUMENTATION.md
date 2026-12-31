# Technical documentation

What each part of ScamShield does and where its code is. Diagrams: [PROJECT_ARCHITECTURE.md](PROJECT_ARCHITECTURE.md).
Reasons behind the choices, and interview questions: [docs/HOW_IT_WORKS.md](docs/HOW_IT_WORKS.md).
Endpoints: [docs/API.md](docs/API.md). Numbers: [docs/RESULTS.md](docs/RESULTS.md).

## 1. API (`backend/app/`)

| File | Job |
|---|---|
| `main.py` | Starts the app, loads the model, sets security headers, turns database and model errors into clear 503 answers, health check |
| `config.py` | All settings, read from environment variables. `.env.example` lists them with placeholders |
| `auth.py`, `security.py` | Accounts, bcrypt password hashes, signed login tokens with a version number so they can be revoked |
| `ratelimit.py` | Sliding-window limits per visitor and per account, in memory with a size cap |
| `bodylimit.py` | Refuses requests above 64 KB before reading them fully |
| `schemas.py` | Input rules. A message must have 1 to 2,000 characters |
| `db.py` | MongoDB connection and indexes; saved checks expire after 90 days |
| `routers/check.py` | Analyse a message; save, list and delete checks |
| `routers/lookup.py` | Check one phone number, UPI ID, e-mail address, link or `upi://` link |
| `routers/reports.py`, `insights.py`, `admin.py` | Community reports, dashboard, moderation |

`services/` holds the logic:

| File | Job |
|---|---|
| `analyzer.py` | Combines model, rules and reports into score, verdict, reasons and advice |
| `classifier.py` | Loads the model file once at start; returns the probability, the scam type and each word's contribution |
| `rules.py` | 15 red-flag rules with negation in English and Hinglish |
| `identifiers.py` | Finds phones, UPI IDs, links and e-mail addresses |
| `urls.py`, `upi.py`, `emails.py` | Judge one link, UPI ID or e-mail address |
| `indic.py` | Word lists that look for scam signs in Hindi, Marathi, Bengali, Telugu, Tamil, Kannada, Malayalam, Gujarati, Punjabi, Odia and Urdu; turns the signs into a score. The model is not used for these messages |
| `community.py` | Counts reports that qualify. If the database does not answer in 1.5 seconds, the check goes on without them |
| `privacy.py` | Masks one-time codes, card and account numbers before anything is saved |
| `safebrowsing.py`, `mailer.py`, `outbound.py` | Optional outside services, off without a key |

**E-mail rules** (`emails.py`): a look-alike of an official domain, a brand name in an unofficial domain, or a brand claiming to write
from a free mail provider raises the risk. An address that passes is not proof of a genuine sender, because senders can be faked.

## 2. Text processing (`backend/ml/preprocess.py`, `features.py`)

1. Letters are lower-cased. A run of digits is replaced by a token for its length, so a 6-digit code, a 10-digit phone number and a
   12-digit reference look different but the exact numbers do not matter. The text length never changes, so highlights point at
   the right characters.
2. Two TF-IDF vectorizers: word 1-2-grams (12,000) and character 3-5-grams inside words (20,000). Character pieces survive spelling
   tricks and Hinglish variants.
3. Stop words stay, because "not" changes the meaning.
4. Links, UPI IDs, phones and e-mails are also extracted from the original text for the rules.

## 3. Data (`backend/ml/data/`)

Every dataset has a loader, a licence, a source version and a SHA-256 hash in `backend/data/manifest.json`. Raw data is downloaded by
script and never committed. Details, class balance and quality checks: [backend/data/README.md](backend/data/README.md).

## 4. Training (`python -m ml.train`)

Configuration: `experiments/configs/reported-plus-indic.json`.

1. **Fit** on 27,036 training messages. Scam and normal messages count equally *inside each dataset* (`experiment.row_weights`);
   otherwise the model would learn "SMS from the reported set are always scams".
2. **Model:** logistic regression (`C = 4`) with sigmoid calibration in 3 folds. Messages from one template stay in one fold.
3. **Scam type:** a second logistic regression with 14 types, trained on template messages only.
4. **Threshold** for the model: chosen on 4,317 validation messages.
5. **Combiner** (`ml/fusion.py --save`): a small logistic regression over the model's log-odds and the rule flags, fitted on validation.
   It ships only if it beats the hand-weighted formula in 5-fold validation; it did.
6. **Cut-offs**, also on validation: "potential scam" where at most 1.5% of normal messages reach, "needs verification" where at most
   3% reach, "uncertain" down to the score that at most 3% of scams stay below.
7. The result is `backend/models/scamshield-2.3.0.joblib` (2.4 MB) and its model card with data hashes, library versions, metrics,
   cut-offs and limitations. The API refuses to load a card and a model that do not belong together.

Models compared on the same splits: majority class, rules only, Naive Bayes, logistic regression (with and without calibration), linear
SVM, Random Forest and Gradient Boosting. Logistic regression and linear SVM were level and ahead of the tree models, so the simple,
explainable one ships.

## 5. Evaluation

| Command (from `backend/`) | What it measures |
|---|---|
| `python -m ml.train` | Classifier on validation and test data, all compared models |
| `python -m ml.system_eval --split test` | The whole system as users see it: flagged, uncertain, called safe, with 95% ranges |
| `python -m ml.report` | 5-fold cross-validation, classification reports, confusion matrices, ROC and precision-recall curves (needs `requirements-ml.txt`) |
| `python -m ml.regression --split dev` | 59 hand-written messages |
| `python -m ml.indic_eval --part test` | Messages in Indian scripts |
| `node frontend/scripts/ocr-check.cjs` | The screenshot reader, on made-up pictures |
| `python -m ml.data.audit` | Missing values, duplicates, overlap between training and test data |

Each run writes a dated folder in `experiments/results/`. Test data is never used to choose anything; the one time a test result led to
a change is written down in [experiments/README.md](experiments/README.md).

## 6. Prediction and explanation

The score runs from 0 to 100. The API returns `Safe`, `Suspicious` or `Scam` plus a `status`; the website shows them as "Likely
legitimate", "Needs verification" and "Potential scam", or "Uncertain" when `status` is `insufficient_confidence`.

- **Words:** for a linear model, weight × TF-IDF value is that word piece's exact share of the log-odds. Shares are spread over the
  characters they cover and joined into phrases.
- **Reasons:** each rule that fired, in plain words.
- **Limits of the explanation:** it shows why the *system* reacted. It does not prove that a message is fraud, and the page says so.
- **Probability:** calibrated on data where scams are far more common than in daily life, so the site calls it a risk score.

A check takes about 5 ms of computing. If the model cannot be loaded, message checks answer 503 and link/UPI checks still work.

## 7. Website (`frontend/src/`)

| Part | Job |
|---|---|
| `pages/Landing.tsx` | Introduction, checker, how it works, key features, safety advice |
| `components/Analyzer.tsx` | Input, samples, loading and error states, sends the message |
| `components/ScreenshotReader.tsx`, `lib/ocr.ts` | Reads a picture with Tesseract in the browser. The program and its language files are served by our own site (`scripts/copy-ocr.mjs`) and loaded only when used |
| `pages/Help.tsx`, `lib/complaint.ts` | What to do after a scam; writes a complaint text in the browser |
| `components/VerdictPanel.tsx`, `lib/verdict.ts` | Result words, reasons, advice, disclaimer, technical details |
| `pages/` Links, Reports, History, Insights, Account, Model, Privacy | One page per feature |
| `lib/api.ts` | All requests; "waking up" banner, retries, error texts |
| `public/sw.js` | Lets the site be installed; caches the page shell, never API answers |

`vercel.json` holds the forwarding rule and the browser security headers (Content-Security-Policy and others).

## 8. Privacy and security

- Guest checks are not stored. Message text is never written to the logs.
- "Save to history" is a choice; codes and account numbers are masked first, and saved checks are deleted after 90 days.
- Accounts can be exported and deleted by their owner. Passwords are stored only as bcrypt hashes.
- Secrets live in the hosting settings. CI checks both package lists for known vulnerabilities.
- There are no file uploads. Screenshots are read in the browser, and the complaint form on the help page sends nothing.
