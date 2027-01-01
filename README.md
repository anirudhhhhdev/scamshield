# ScamShield

[![CI](https://github.com/anirudhhhhdev/scamshield/actions/workflows/ci.yml/badge.svg)](https://github.com/anirudhhhhdev/scamshield/actions/workflows/ci.yml)

**Paste a suspicious message, UPI ID, link or e-mail address and see whether it looks like a scam, why, and what to do.**

- **Live app:** https://scamshield-anirudh-ed2c.vercel.app. No sign-up is needed; *Try the demo* signs you in to a sample account.
- **API health:** https://scamshield-api-qtja.onrender.com/api/health. It runs on a free server, so the first request after 15 idle minutes can take about a minute.

![Result for a fake KYC message: potential scam, the reasons, what to do, highlighted words](docs/screenshots/check-scam.png)

> ScamShield is an automated risk assessment and a student project. It can be wrong and cannot guarantee that a message is safe.

## 1. Overview

ScamShield reads an SMS, WhatsApp message or e-mail text and answers with one of four results:

| Result | Meaning |
|---|---|
| **Potential scam** | Strong signs of a scam |
| **Needs verification** | Some clear warning signs; check with the sender through an official channel |
| **Uncertain** | Mixed signs, or too little text to judge |
| **Likely legitimate** | No strong signs found. This is not a promise |

It also shows the reasons, highlights the words that raised the score, says what to do next, and guesses the scam type (14 types).
**Three more ways it helps:**

- **Check a screenshot.** Choose or paste a picture of a message. The text is read inside your browser; the picture is never uploaded.
- **Indian languages.** Word lists look for scam signs in Hindi, Bengali, Marathi, Telugu, Tamil, Gujarati, Urdu, Kannada, Odia, Malayalam and Punjabi.
- **[I've been scammed](https://scamshield-anirudh-ed2c.vercel.app/help).** Steps for the first hour, a button to call 1930, and a complaint text ready to copy for cybercrime.gov.in.

Separate checkers look at UPI IDs, `upi://` payment links, web links and e-mail addresses. With a free account you get a history with
masked codes, community reports, insights, and export or deletion of your data. It can be installed as an app on a phone.

## 2. Problem statement

Fake KYC warnings, UPI "collect" requests, job offers and "digital arrest" threats arrive by SMS and WhatsApp. They are written to cause
hurry and fear, and many people have no quick way to get a second opinion before they click, pay or share a code.

## 3. Proposed solution

A free website that gives a second opinion in seconds and **explains itself**. It combines a small machine learning model, which learns
wording from thousands of messages, with hand-written rules for things a genuine sender does not do, such as asking for your OTP. When
the signs are mixed it says so instead of guessing.

## 4. Architecture

```mermaid
flowchart LR
    U[Browser] --> V[Website: React on Vercel]
    V -->|/api| R[API: FastAPI on Render]
    R --> M[Model: TF-IDF + logistic regression]
    R --> K[Rules, link, UPI and e-mail checks]
    R --> D[(MongoDB Atlas)]
```

More diagrams: [PROJECT_ARCHITECTURE.md](PROJECT_ARCHITECTURE.md). Every component: [TECHNICAL_DOCUMENTATION.md](TECHNICAL_DOCUMENTATION.md).

## 5. Technologies

| Layer | Choice |
|---|---|
| Website | React 19, TypeScript, Vite, react-router, recharts, plain CSS |
| API | FastAPI, Pydantic, Motor (MongoDB), PyJWT, bcrypt, tldextract |
| Machine learning | scikit-learn, numpy, joblib |
| Screenshot reader | Tesseract.js 7 (open source), running in the browser |
| Tests and CI | pytest, vitest, Playwright, axe-core, GitHub Actions, Docker, Dependabot |
| Hosting (all free plans) | Vercel, Render, MongoDB Atlas |

## 6. ML workflow

1. **Clean:** lower-case the text and replace each number by a token for its length. Words like "not" stay, because they change the meaning.
2. **Features:** TF-IDF over single words, word pairs and short character pieces (32,000 features).
3. **Model:** calibrated logistic regression. Naive Bayes, linear SVM, Random Forest and Gradient Boosting were compared: linear SVM was
   level, the others were behind on validation data.
4. **Rules:** 15 red flags that understand "never share your OTP", also in Hinglish.
5. **Combine:** a small learned model turns the probability and the red flags into a score from 0 to 100.
6. **Decide:** cut-offs chosen on validation data, plus a safety floor: a message asking for an OTP or PIN is never "likely legitimate".

## 7. Dataset information

| Dataset | Real? | Rows | Scam / normal | Used for | Licence |
|---|---|---|---|---|---|
| Scam SMS reported by the public, plus normal SMS | Real | 10,302 | 9,411 / 891 | train, validation, test | CC BY 4.0 as declared by the publisher |
| Phishing e-mails and old office e-mails | Real | 4,486 | 1,980 / 2,506 | train, validation, test | same |
| UCI SMS Spam Collection (UK, Singapore) | Real | 5,159 | 642 / 4,517 | train, validation, test | CC BY 4.0 |
| Indian messages from our own templates | **Synthetic** | 10,364 | 5,920 / 4,444 | train, validation, test | MIT (this repository) |
| Indian messages written by AI (`ushaar_ai_written`) | **Synthetic** | 5,788 | 2,167 / 3,621 | train, validation, test | CC BY 4.0 |
| Indian messages written by AI, other author (`indic_ai_written`) | **Synthetic** | 1,580 | 797 / 783 | test only | CC BY 4.0 |
| all-scam-spam, short texts in many languages | Real | 8,389 | 3,591 / 4,798 | test only | Apache-2.0 |

The first two come from [rasheq/scam-shield-sms](https://huggingface.co/datasets/rasheq/scam-shield-sms), which combines work by several
research groups. Its publisher declares CC BY 4.0; I could not confirm the licence of every original source, so the data is credited,
downloaded by script and **never copied into this repository**. Credits, missing values, duplicates and overlap checks:
[backend/data/README.md](backend/data/README.md).

## 8. Model evaluation

What the **whole system** says about test messages that were kept out of training. For scams, "flagged" should be high; for normal
messages, low. "Flagged" means potential scam or needs verification.

| Test messages | Flagged, old v2.1.0 | Flagged, new v2.3.0 (95% range) | Called likely legitimate, old → new |
|---|---|---|---|
| **Real scam SMS** (941) | 35.2% | **85.5%** (83.2 to 87.6) | 37.0% → **7.8%** |
| Real normal SMS (92) | 3.3% | 8.7% (4.5 to 16.2), **worse** | 83.7% → 87.0% |
| Real phishing e-mails (198) | 61.1% | **96.0%** (92.2 to 97.9) | 20.2% → 1.0% |
| Real normal e-mails (251) | 7.2% | 0.8% (0.2 to 2.9) | 63.3% → 97.6% |
| Real UK/Singapore spam SMS (96) | 90.6% | 90.6% (83.1 to 95.0) | 2.1% → 5.2%, **worse** |
| Real UK/Singapore normal SMS (678) | 0.1% | 0.3% (0.1 to 1.1) | 97.5% → 97.2% |
| Synthetic Indian scams, other author (797) | 76.5% | 86.6% (84.0 to 88.8) | 9.8% → 5.9% |
| Synthetic Indian normal, other author (783) | 10.6% | 15.4% (13.1 to 18.1), **worse** | 51.3% → 65.9% |

Sources: [old](experiments/results/system-test-v2.1.0-20261230-135356/summary.md) · [new](experiments/results/system-test-v2.3.0-20261231-214857/summary.md).

**Messages in Indian scripts** use word lists instead of the model. Test messages, none of them a real Indian message:

| Test messages | Scams flagged, before → now | Normal messages flagged, before → now |
|---|---|---|
| Hindi, written by AI (86 / 72) | 31.4% → **73.3%** | 1.4% → 4.2%, **worse** |
| Bengali SMS from Bangladesh, real and written (179 / 206) | 11.7% → **53.6%** | 0% → 2.4%, **worse** |
| Nine other languages, machine-translated (450 / 450) | 22.7% → **64.4%** | 0% → 5.1%, **worse** |

The rest get "Uncertain"; none is called likely legitimate. Runs: [before](experiments/results/indic-test-before-20261231-215641/summary.md) · [now](experiments/results/indic-test-after-20261231-215645/summary.md).

**Screenshot reader:** about 98% of the characters were right on 144 made-up screenshots in 12 languages, and 141 of them got the same answer as the
typed text ([run](experiments/results/ocr-synthetic-20261231-214107/summary.md)). Real screenshots will read worse.

![ROC and precision-recall curves on real reported SMS](docs/screenshots/roc-pr-reported-sms.png)

- **What improved:** far fewer missed scams, which is the most dangerous mistake.
- **What it cost:** more false alarms on some normal messages, and on the old UK/Singapore set the classifier's F1 fell from 0.979 to 0.924.
- **How stable:** 5-fold cross-validation of the classifier on reported SMS gives recall 0.896 ± 0.006 and F1 0.940 ± 0.004
  ([report](experiments/results/report-v2.3.0-20261230-135505/summary.md)).
- **Hand-written messages** (not real): 33 of 35 development and 23 of 24 held-out messages pass
  ([run](experiments/results/regression-v2.3.0-final-20261230-135329/summary.md)).
- Accuracy alone would mislead: on the reported SMS test set, always answering "scam" is 91% accurate.

Every number, including the bad ones: [docs/RESULTS.md](docs/RESULTS.md).

## 9. Installation (Windows PowerShell)

You need Python 3.11, Node 20 or newer, and MongoDB on `mongodb://127.0.0.1:27017` (MongoDB Community Server, or
`docker run -d -p 27017:27017 mongo:8`).

```powershell
git clone https://github.com/anirudhhhhdev/scamshield.git
cd scamshield\backend
python -m venv .venv; .venv\Scripts\activate
pip install -r requirements-dev.txt
copy .env.example .env
cd ..\frontend
npm ci
```

On macOS or Linux, use `source .venv/bin/activate` and `cp .env.example .env`.

## 10. Execution

```powershell
cd backend
python -m scripts.seed                       # optional: demo account with sample data
uvicorn app.main:app --port 8001 --reload    # API docs: http://127.0.0.1:8001/docs
```

In a second terminal:

```powershell
cd frontend
npm run dev                                  # http://localhost:5173
```

**Tests** (what was run and the results: [TESTING_REPORT.md](TESTING_REPORT.md)):

```powershell
cd backend;  python -m pytest -q; ruff check .      # needs MongoDB running
cd ..\frontend; npm test; npx oxlint; npm run build
```

Browser test: `PYTHON=python bash e2e/run_e2e.sh` in Git Bash, after a one-time `python -m playwright install chromium`.

**Training** (the finished model is already in `backend/models/`):

```powershell
cd backend
python -m ml.data.registry                   # downloads and builds the datasets
python -m ml.train                           # trains and evaluates the classifier
python -m ml.fusion --save                   # combiner and cut-offs, from validation data
python -m ml.system_eval --split test --save # scores the whole system
```

## 11. API documentation

`POST /api/check/analyze` with `{"text": "...", "sender": "optional"}` returns the verdict, score, probability, reasons, highlights and
advice. No account is needed; guests get 20 checks a minute and 300 a day.

```bash
curl -X POST https://scamshield-api-qtja.onrender.com/api/check/analyze -H "Content-Type: application/json" -d '{"text": "Your account is blocked. Share the OTP to unblock it."}'
```

All endpoints, limits and errors: [docs/API.md](docs/API.md).

## 12. Screenshots

| Insights (demo account, generated sample data) | UPI checker | Phone |
|---|---|---|
| ![Insights](docs/screenshots/insights.png) | ![UPI checker](docs/screenshots/upi-checker.png) | ![Phone](docs/screenshots/mobile-check.png) |

Made from the real app with `node frontend/scripts/screenshots.cjs`.

## 13. Deployment

Merging to `main` deploys the site to Vercel and the API to Render. Everything runs on free plans, so the API sleeps after 15 idle minutes
and wakes in about a minute. Set-up steps, settings, limits and troubleshooting: [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

## 14. Limitations

- Some real scams are still called likely legitimate (8% of the reported SMS in the test), and some genuine messages are flagged.
- **Genuine** Indian bank, courier and shop messages are rare in public data, so false alarms on them are measured on synthetic text only.
- Scam types are learned from synthetic templates only.
- The model knows only English and Hindi in English letters. For Indian scripts, word lists are used that no native speaker has checked. They miss scams that use other words, so such a message is never called "likely legitimate".
- The screenshot reader makes mistakes on small or blurred pictures, especially in links. It was tested on made-up screenshots only.
- The probability is a risk score, not the real chance of fraud.
- Lists of official domains and UPI handles are kept by hand and are not complete.
- Saved history is masked automatically, and masking can miss unusual formats. Guest checks are not saved at all.

## 15. Future improvements

- Collect genuine Indian messages with consent ([tool and rules](backend/data/realworld/README.md)) and lower the false alarms.
- Switch on password reset by e-mail and Google Safe Browsing; both are built and wait for free keys.
- Have native speakers check the word lists, then train a model on real messages in Indian languages.

## More documents

| Document | Contents |
|---|---|
| [docs/HOW_IT_WORKS.md](docs/HOW_IT_WORKS.md) | Each technique in simple words, weaknesses, 37 interview questions |
| [docs/RESULTS.md](docs/RESULTS.md) | All results, old and new |
| [PROJECT_AUDIT.md](PROJECT_AUDIT.md), [SCAMSHIELD_PROGRESS.md](SCAMSHIELD_PROGRESS.md) | What was found, what was done, what is left |
| [experiments/README.md](experiments/README.md) | How experiments are run and stored |

Licence: [MIT](LICENSE).
