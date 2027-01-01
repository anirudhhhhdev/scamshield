# How ScamShield works

This document explains the whole system for someone new to it: what happens to a message, every ML and data technique that is **actually used** (with the file it lives in), how it is evaluated, where it is weak, and the questions an interviewer is likely to ask.

It describes model **2.3.0**; older versions are mentioned where they explain a choice.

Numbers quoted here come from [RESULTS.md](RESULTS.md), which links each one to its run folder in `experiments/results/`.

## 1. What happens when you press "Check"

```text
Browser (React, Vercel)                       API (FastAPI, Docker on Render)                 MongoDB Atlas
-----------------------                       --------------------------------                -------------
Analyzer.tsx: 700 ms after typing stops        routers/check.py  analyze_live
(15+ chars) or on "Check"                       1. rate limit (guest per IP / user)  ratelimit.py
  POST /api/check/analyze  {text, sender}  -->  2. identifiers.extract: phones, UPI IDs, e-mails, URLs, upi:// links
  (Vercel rewrites /api/* to Render)            3. community.report_counts  ----------------------> reports (cached 60 s)
                                                4. in a thread pool, with a timeout:
                                                   rules.check  -> red flags, notes, highlighted spans
                                                   classifier.predict -> P(scam), category, word weights
                                                5. analyzer: fuse -> 0-100 score -> verdict, or "can't tell"
VerdictPanel.tsx  <--  JSON (score, verdict, status, flags, spans, advice, thresholds)
  simple view: verdict, reasons, words, score, 3 actions, disclaimer
  "Technical details": score meter, flags, model probability
```

"Save to history" calls `POST /api/checks`, which runs the same analysis, masks OTPs and account numbers (`services/privacy.py`) and stores the result. A TTL index deletes it after 90 days (`db.py`).

## 2. Techniques used, and where

### Data (`backend/ml/data/`, `backend/ml/templates.py`)

| Technique | File | Notes |
|---|---|---|
| Real scam SMS reported by the public, normal SMS, phishing and office e-mails | `ml/data/reported.py` | the biggest step in 2.3.0; hidden links and numbers in the source are removed |
| **Synthetic** AI-written Indian messages by two other authors | `ml/data/ushaar.py` (training), `ml/data/indic_ai.py` (test only) | teach and test genuine-looking bank, tax and courier messages |
| Real labelled SMS: UCI SMS Spam Collection (CC BY 4.0) | `ml/data/uci.py` | English, UK/Singapore, 2011, generic spam vs ham |
| Out-of-domain test set: all-scam-spam (Apache-2.0) | `ml/data/scamspam.py` | email-like text, only used for testing |
| **Synthetic** Indian scam and legit messages from templates | `ml/templates.py`, `ml/data/synthetic.py` | generator 2.1: 14 categories (new: `digital_arrest`), slot filling (names, amounts, banks, links) |
| Template-level split | `ml/data/synthetic.py` | templates are split by index into train / val / test, so test messages come from templates the model never saw |
| Dataset manifest with hashes and licences | `ml/data/registry.py`, `data/manifest.json` | every training run records which data it used |
| Data quality report | `ml/data/audit.py` | missing values, duplicates, overlap between train and test |
| Hand-written regression set, dev + holdout | `tests/data/handwritten_messages.jsonl`, `ml/regression.py` | 59 messages written by hand (not real); holdout scored once |
| Real-message tooling (no data yet) | `ml/realworld.py`, `data/realworld/README.md` | consent rules, auto-masking, evaluation only |

### Model (`backend/ml/`)

| Technique | File | Why |
|---|---|---|
| Text normalisation: lower-case, digit runs → **length-bucket** tokens | `ml/preprocess.py` (`normalize_buckets`) | an OTP (4–6 digits), a phone (10) and a UPI reference (12) look different to the model, but the exact digits don't matter. Length-preserving, so highlight offsets still match the original text |
| TF-IDF word 1–2-grams + char_wb 3–5-grams | `ml/features.py` | words catch phrases ("collect request"); character n-grams survive typos, Hinglish spellings and look-alike links |
| Equal weight for scam and normal messages **inside each dataset** | `ml/experiment.py` (`row_weights`) | one source is 91% scams; without this the model would learn the source, not the scam |
| Logistic regression | `ml/models.py` | fast (~2 ms), small (~2 MB), exactly explainable |
| Sigmoid calibration with **GroupKFold** by template | `ml/models.py` | probabilities you can read as "how likely"; grouping stops near-duplicate messages from sitting in both calibration folds |
| Multinomial logistic regression for the scam category | `ml/models.py` | 14 classes, trained on synthetic labels only |
| Explanations = coefficient × TF-IDF value per n-gram | `app/services/classifier.py` | spread over the characters each n-gram covers, merged into phrases |
| Operating points chosen on validation | `ml/evaluate.py`, `ml/train.py` | Scam: at most 1.5% of normal validation messages reach it; Suspicious: at most 3% |
| Uncertain zone (abstention) | `ml/evaluate.py`, `app/services/analyzer.py` | scores from 37 to 63 get "Uncertain"; at most 3% of validation scams score lower than that |
| Learned score combiner (B7) | `ml/fusion.py`, `analyzer.fuse_learned` | see §3 |

Compared but not shipped: Naive Bayes, linear SVM, Random Forest and Gradient Boosting (all in `ml/models.py`).

Research-only: 5-fold CV grid search and a corrected resampled t-test (`ml/tuning.py`, `ml/analysis.py`), and a DistilBERT comparison (`ml/transformer.py`).

### Rules (`backend/app/services/rules.py`, `urls.py`, `upi.py`)

| Rule | Weight | Notes |
|---|---|---|
| `asks_secret`: OTP / PIN / CVV / password | 0.40 | not fired when negated ("never share your OTP") or for a harmless recipient (driver, delivery partner) — those become a short caution note instead |
| `upi_collect`: collect request / "PIN to receive money" | 0.35 | a plain "you have a collect request" is a caution note, not a red flag |
| `extortion`: pay or I leak your video (English, Hinglish) | 0.30 | |
| `threat`: arrest, police, CBI, legal action | 0.25 | |
| `app_install`: APK, AnyDesk, screen sharing | 0.25 | |
| `risky_link` | 0.25 / 0.15 | from the link checker (high / medium) |
| `personal_upi` | 0.20 / 0.10 | from the UPI checker |
| `impersonation`, `money_lure`, `fee_first`, `non_official_sender` | 0.15 each | |
| `urgency` | 0.12 | |
| `prize_hype`: "You won" with emoji / caps | 0.10 | |
| `format_anomaly` | 0.08 | |
| `risky_email` | see `emails.py` | brand name or look-alike in an unofficial e-mail domain, or a "bank" writing from a free mail address |

- **Indian scripts** (`indic.py`): more than 30% Hindi, Telugu, Tamil ... letters means that the model is left out, because it never saw such words. Word lists look for the same signs (secret code, KYC, prize, fee, threat, blocked account, "click", "pay", "call") and each sign has a hand-chosen weight, joined with noisy-OR. No signs means "Uncertain", never "Likely legitimate".
- **Negation** (`rules.negated`) looks for "not / never / don't / mat / nahi / kabhi nahi / मत / नहीं" in the same sentence, before the match or inside it ("OTP kisi ko mat batayein"). A "but / only / sirf / lekin" in between cancels it ("don't worry, just share the OTP" still fires).
- **Safety floor** (`analyzer.SAFETY_FLOOR_RULES`): if `asks_secret`, `upi_collect`, `app_install`, `prize_hype` or `extortion` fires, the verdict is at least Suspicious, whatever the score. These are things a legitimate sender never does.
- **Own place** (`own_place.py`): when only the model or plain urgency speaks against a message, and it just sends you to your own branch, an office or the official app with no link, number, code or reply, the verdict is "Uncertain" instead of scam. It is never "Likely legitimate" because of this rule.
- **Link checker** (`urls.py`):
  - The registrable domain comes from the Public Suffix List snapshot bundled with `tldextract` (no network), including private suffixes like `web.app`.
  - Look-alike detection uses edit distance to official domains.
  - It also flags punycode, raw IPs, shorteners, cheap TLDs, free hosting and `.apk` downloads.
  - A brand name alone is **medium**; a brand plus another bad sign is **high**.
- **UPI checker** (`upi.py`):
  - Uses a list of known PSP handles; a handle one or two letters away from a known one is **high**.
  - Bait words in the name ("refund", "kyc") are also flagged.
  - An unknown handle is only **info**, because the list is incomplete.

### Community reports (`backend/app/services/community.py`)

- A report counts only if the reporter's account is **at least 24 hours old** and is **not** the demo account.
- An identifier affects scores only once **3 or more** different people have reported it. The community part of the score is then `min(0.6, 0.1 × n)`.
- Admins (`ADMIN_EMAILS`) can hide an identifier.
- Other users see only links and UPI IDs, with "Reported by N users (unverified)". Phone numbers are masked, and notes are never shown.

## 3. Turning signals into one score (B7)

v2.0.0 used a hand-written **noisy-OR**: `risk = 1 − (1 − 0.9·p)(1 − R)(1 − C)`. Here *p* is the model probability, *R* is the sum of rule weights (capped at 0.6) and *C* is the community factor. The weights were guesses.

Since v2.1.0 there is a **learned combiner** (`ml/fusion.py`): a logistic regression on `[logit(p), one 0/1 column per rule]`.

- **Fitting:** it is fitted on the **validation** split. The base model never saw that split, so the model's probabilities there are honest.
- **Rare rules:** a rule needs at least 20 hits on validation to get a learned weight. Rarer rules (`prize_hype`, `risky_email`, `non_official_sender`) keep their hand weight and are added with noisy-OR, as are community reports.
- **Comparison:** to compare it fairly with noisy-OR on the same data, the combiner's validation scores are **5-fold out-of-fold**.
- **Selection rule, written before looking at test:** use the learned combiner only if its validation log-loss is lower **and** its PR-AUC is at least as high.

In v2.3.0 it won again on validation (log-loss 0.165 → 0.124), now with real reported scams in the validation data. In v2.1.0 the cut-offs were 85 and 86, so "Suspicious" was almost empty; the new targets give 64 and 81 plus an uncertain zone from 37.

## 4. How it is evaluated

- **Splits:**
  - train is used to fit
  - val is used to choose the threshold, cut-offs, uncertain band, number mode and fusion
  - test is scored once
  - synthetic splits are by template
- **Test sets:** real reported SMS, real e-mails, UCI (real), all-scam-spam (real, other domain), our held-out templates and two AI-written Indian sets (synthetic).
- **Metrics:**
  - precision / recall / F1 at the chosen threshold (accuracy would mislead at 13% spam)
  - PR-AUC and ROC-AUC
  - confusion matrix
  - Brier score and ECE for calibration
  - coverage and selective accuracy for abstention
- **Whole system** (`ml/system_eval.py`): how many messages users would see flagged, uncertain or called safe, with 95% (Wilson) ranges.
- **Cross-validation and curves** (`ml/report.py`): 5 folds, classification reports, confusion matrices, ROC and precision-recall curves.
- **Hand-written regression set:**
  - 59 messages; pass/fail rules in `ml/regression.py`, e.g. the collect-request message R07 may be Suspicious but must never be Scam
  - dev was used while fixing; holdout was written first and is scored once per version (17/24, 22/24, now 23/24)
  - `tests/test_realworld_messages.py` asserts the dev guarantees in CI
- **Your own messages:** `python -m ml.realworld eval` once consented messages exist. None exist yet.

## 5. Security and abuse design

### Rate limiting and client IPs (A5, A7, A8)

Limits live in `app/ratelimit.py`:

- **Storage:** sliding windows in a `cachetools.TTLCache` with a hard cap of 20,000 keys, so memory stays bounded. They are per process; one Render instance is fine, while several instances would need Redis.
- **Limits:**

  | Action | Limit |
  |---|---|
  | Register | 5 per hour per IP |
  | Guest checks | 20 per minute and 300 per day per IP |
  | Signed-in checks | 60 per minute per user, 120 per minute per IP |
  | Lookups | 30 per minute per user, 60 per minute per IP |
  | Reports | 10 per day per user |
  | Demo account writes | 30 per hour |

- **Response:** 429 with `Retry-After`; the UI turns it into "please wait about N seconds".

Every proxy appends the address it received the request from to the **right** of `X-Forwarded-For`; the leftmost entry is whatever the client wrote. So the app takes the N-th entry **from the right**, where N = `TRUSTED_PROXY_HOPS`. It is 0 in development (headers ignored, a spoof test checks this) and 1 by default in production.

- **Through the site:** browser → Vercel → Cloudflare (Render's edge) → Render's load balancer → app. Measured on the live site on 23 Dec 2026, the chain is `[client, Vercel, Cloudflare, Render internal]`: **4 entries**, so the right setting is **4**. With 2, the app picked Cloudflare's address, which many visitors share. A forged `X-Forwarded-For` sent through the site was dropped by Vercel.
- **Directly to onrender.com:** Vercel is skipped, so the chain is one shorter. A direct caller who sends a forged header can pick their own IP (confirmed on the live API), and direct callers who send none share one bucket. The per-user limits and the per-email login delay still apply.
- **Check it again if hosting changes:** the number depends on the host's proxies. `GET /api/admin/ip-debug` shows the chain. Steps are in [DEPLOYMENT.md](DEPLOYMENT.md#7-set-trusted_proxy_hops).

### Login lock-out trade-off (A6)

Failed logins are limited in two ways:

1. **Per (email, IP):** 10 failures in 5 minutes give 429. This stops one attacker from guessing quickly, but an attacker cannot lock a real user out from a different IP.
2. **Per email, from any IP:** after 5 failures each further attempt must wait 1, 2, 4 … seconds, capped at **30 s**. This slows a distributed guessing attack (many IPs, one account) without a hard lock.

The trade-off: a hard per-email lock-out would stop distributed guessing completely, but anyone who knows your email could then lock you out forever. A per-IP-only limit lets a botnet guess freely. The growing, capped delay is the middle ground: an attacker gets at most about 120 guesses an hour per account, and a real user waits at most 30 seconds. A correct password resets the counters.

### Accounts and tokens (A10, A11)

- **Passwords:** hashed with bcrypt, which only uses the first 72 bytes, so longer passwords are rejected with a clear message.
- **Revoking tokens:** each JWT carries `tv` (token version). Logging out everywhere, changing the password or deleting the account bumps the version, so old tokens get 401.
- **Password reset by e-mail (optional):** the link holds a signed token that lasts 30 minutes. It carries `tv`, and using it bumps `tv`, so it works once. It has its own audience, so it cannot be used to sign in. The answer is the same for unknown addresses, and the e-mail is sent after the response, so timing reveals nothing either. The token sits after `#` in the link, which browsers never send to a server.
- **Errors:** a database error gives **503** (not 401), so the UI says "try again" instead of signing you out.
- **Startup:** the app starts even when MongoDB is down. Indexes are created by a background task that retries with back-off, and `/api/health` answers `{"status": "degraded"}` instead of crashing.

### Google Safe Browsing (B8, optional)

With a key, links are also looked up in Google's list of dangerous sites (`app/services/safebrowsing.py`).

- A listed link makes the message **Scam**, whatever the model says.
- Only the link is sent, without the part after `?` or `#`. The message is never sent.
- Results are cached for 5 minutes. If Google does not answer within 2 seconds, the check is skipped and our own rules still apply.
- "Not listed" is not proof that a link is safe, because new phishing pages take time to be listed.

### Cold start (A3)

Render's free instance sleeps after 15 idle minutes. The frontend:

- pings `/api/health` on load
- shows "Waking up the free server…" when any request takes more than 3 s
- retries the first request twice if Vercel's proxy times out

No external pinger is used: Render's 750 free instance hours per month are shared by all of the owner's services.

## Known weaknesses

- **Genuine Indian messages are missing:** the reported scams are real, but real bank, courier and shop messages from India are not public. On AI-written ones by another author, 17% are flagged by mistake.
- **Missed scams:** 8% of the real reported SMS in the test are still called likely legitimate.
- **Old UK/Singapore SMS got a little worse:** classifier F1 0.979 → 0.924.
- **Scam types** are learned from synthetic templates only.
- **Other domains:** on short multilingual e-mail fragments recall is low (0.38).
- **Hand-written set:** written by the same person who wrote the rules, so it is optimistic.
- **Hand-made lists:** the official domain and PSP handle lists are hand-maintained and incomplete. NPCI's list could not be downloaded from the build sandbox.
- **Rules:** they are regexes. A scammer who avoids the exact words, gets past them. The word lists for Indian scripts were made without native speakers.
- **Screenshots:** small or blurred pictures are read with mistakes, mostly in links, so the page asks the user to check the text.
- **Community reports:** they can still be gamed by three accounts that are a day old.
- **Client IP:** depends on `TRUSTED_PROXY_HOPS` matching the host's proxies (4 today), and callers who skip the website and call Render directly can forge it, which gets them past the per-IP limits (§5).
- **Small sets:** only 92 real normal SMS are in the reported test set, so its false-alarm rate has a wide range (4.5 to 16.2%).

## Interview questions (short answers)

1. **What does ScamShield do?** It takes an SMS or WhatsApp message and says potential scam, needs verification, likely legitimate or uncertain. It shows why (highlighted words and red flags) and what to do.
2. **Why TF-IDF + logistic regression and not a transformer?** Scam SMS are short and use loud keywords. The linear model is about 2 ms per message, about 2 MB, exactly explainable and fits Render's 512 MB. I measured DistilBERT: it ranked slightly better but had lower F1 at its threshold, used about 1 GB of RAM and missed the same Hinglish messages.
3. **Why both word and character n-grams?** Words catch phrases; character n-grams handle typos, Hinglish spellings and look-alike links.
4. **What is char_wb?** Character n-grams taken only inside word boundaries, so they don't mix the end of one word with the start of the next.
5. **Why replace digits?** Exact numbers don't generalise. v2.0.0 replaced every digit with 0, which made a long legit amount look like a scam amount. v2.1.0 replaces a digit run by its length bucket (OTP-like, phone-like, reference-like); I chose that on validation.
6. **What is calibration and why do you need it?** It makes the predicted probability match the real frequency. The API shows a probability, so it has to mean something. I use sigmoid calibration and measure it with ECE and the Brier score.
7. **Why GroupKFold for calibration?** Messages from one template are near-duplicates. With random folds they leak across folds, and calibration got worse (val ECE 0.050 → 0.123).
8. **How did you choose thresholds?** On validation only, from limits on mistakes: at most 1.5% of normal messages may be called a scam, at most 3% may be flagged at all, and at most 3% of scams may fall below the uncertain zone.
9. **Why PR-AUC and not accuracy?** The classes are unbalanced. In UCI 13% is spam, so always saying "normal" is 87% accurate; in the reported set 91% is scam, so always saying "scam" is 91% accurate. I look at recall, false alarms and PR-AUC.
10. **What is the uncertain zone?** Scores from 37 to 63, just below the flagging cut-off. Too many signs for a normal message, too few to call it a scam, so the app says "Uncertain" instead of guessing.
11. **What is selective accuracy?** Accuracy on the messages the system did answer; coverage is the share it answered. There is a trade-off between the two.
12. **How do rules and the model combine?** A logistic regression on the model's logit and the rule flags, fitted on validation. It replaced a hand-weighted noisy-OR because it won on validation log-loss.
13. **Why fit the combiner on validation, not train?** On train the model's probabilities are over-confident, because it has seen those messages. Validation probabilities are realistic.
14. **Did the learned combiner help?** Yes on validation and on real reported SMS (recall 0.847 → 0.858) and e-mails. On the AI-written sets it gives more false alarms than the hand-weighted formula. I kept it because my selection rule was fixed before looking at the test data.
15. **What is the safety floor?** Some red flags never appear in genuine messages: asking for your OTP, "enter PIN to receive money", "install AnyDesk". If one fires, the verdict is at least Suspicious.
16. **How do you handle "Never share your OTP"?** Negation detection in the same clause, including Hindi/Hinglish words like "mat" and "nahi". A following "but / just / sirf" cancels the negation.
17. **How do you know the rules aren't overfitted to your examples?** The holdout set was written before any fix and scored once per version: 17/24, 22/24, 23/24. It is still hand-written by me, so it is optimistic.
18. **What is in the synthetic data and how do you stop leakage?** Templates with slots (bank, amount, link). The split is by template, so test templates are unseen.
19. **What real data do you have?** Scam SMS reported by the public (many name Indian banks), phishing e-mails, the UCI SMS set and a multilingual spam set. What is missing is genuine Indian bank and shop messages; there is a consent-based collection tool.
20. **What is your biggest weakness?** False alarms on genuine Indian messages. I can only measure them on synthetic text, and there 17% are flagged by mistake.
21. **How are explanations computed?** For a linear model, coefficient × feature value is that n-gram's exact contribution to the log-odds. I spread it over the characters it covers and merge them into phrases.
22. **How do community reports avoid abuse?** A report needs 3+ reporters with accounts older than 24 h, demo reports never count, there are 10 reports a day per user, admins can hide entries, and others see only links and UPI IDs.
23. **How do you find the client IP behind proxies?** Count trusted proxies from the right of `X-Forwarded-For`, never trust the leftmost entry, and verify after deployment with a debug endpoint.
24. **How does the rate limiter avoid running out of memory?** It uses a TTL cache with a size cap: old entries expire and the number of keys is bounded.
25. **What happens when MongoDB is down?** The app still starts, health says "degraded", database errors return 503, and message checks, link checks and UPI checks keep working without community reports.
26. **How do you revoke JWTs without a session table?** A per-user token version in the JWT; bump it to invalidate all old tokens.
27. **What do you store about users?** Name, email and bcrypt hash. Saved checks have OTPs and account numbers masked and are deleted after 90 days. Users can export or delete everything.
28. **How is the free-tier cold start handled?** A health ping on load, a "waking up" banner after 3 s, and retrying a proxy timeout. No keep-alive pinger, because free hours are shared.
29. **How is the link checker built?** The Public Suffix List gives the real domain, which is compared with official domains (edit distance for look-alikes). It also checks punycode, IPs, shorteners, cheap TLDs and free hosting. A brand name alone is only medium.
30. **How would you improve the model next?** Collect consented genuine messages, measure false alarms on them, retrain, then try a multilingual model (MuRIL or IndicBERT) for the Indian scripts, if hosting with more memory is available.
31. **How do you make results reproducible?** Locked dependencies (pip-compile), a dataset manifest with hashes, run folders with config, environment and metrics, and a model card saved next to each artifact.
32. **How is it tested?** 291 backend tests, 55 frontend tests, 8 browser tests, an accessibility audit, and CI with ruff, oxlint, npm audit, pip-audit and a Docker build. See ../TESTING_REPORT.md.
33. **What was your biggest mistake?** I trusted good scores on my own synthetic messages. On real reported scams the live version caught only 35%. Real data and new cut-offs raised that to 86%, at the price of some more false alarms.
34. **What would change for scale?** Redis for rate limits, more API replicas (the model is stateless), drift monitoring on score distributions and abstention rate, and a feedback loop from users.
35. **How do you handle Telugu or Tamil?** The model only knows English and Hinglish, and there is hardly any free labelled data for the other languages. So I use word lists for scam signs, measured on real Bengali SMS and on machine-translated messages. They are a first step: a model trained on real messages in each language would be better.
36. **Why not translate the message to English first?** A free translation service would send private messages to another company, and a translation model does not fit in 512 MB of memory.
37. **How does the screenshot check work?** Tesseract, an open-source text reader, runs inside the browser as WebAssembly. The picture never leaves the device, the server does no extra work and it costs nothing.
