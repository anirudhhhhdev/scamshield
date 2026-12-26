# How ScamShield works

This document explains the whole system for someone new to it: what happens to a message, every ML and data technique that is **actually used** (with the file it lives in), how it is evaluated, where it is weak, and the questions an interviewer is likely to ask.

Numbers quoted here come from [RESULTS.md](RESULTS.md), which links each one to its run folder in `experiments/results/`.

## 1. What happens when you press "Check"

```text
Browser (React, Vercel)                       API (FastAPI, Docker on Render)                 MongoDB Atlas
-----------------------                       --------------------------------                -------------
Analyzer.tsx: 700 ms after typing stops        routers/check.py  analyze_live
(15+ chars) or on "Check"                       1. rate limit (guest per IP / user)  ratelimit.py
  POST /api/check/analyze  {text, sender}  -->  2. identifiers.extract: phones, UPI IDs, URLs, upi:// links
  (Vercel rewrites /api/* to Render)            3. community.report_counts  ----------------------> reports (cached 60 s)
                                                4. in a thread pool, with a timeout:
                                                   rules.check  -> red flags, notes, highlighted spans
                                                   classifier.predict -> P(scam), category, word weights
                                                5. analyzer: fuse -> 0-100 score -> verdict, or "can't tell"
VerdictPanel.tsx  <--  JSON (score, verdict, status, flags, spans, advice, thresholds)
  simple view: verdict, one reason, 3 actions
  "Technical details": score meter, flags, model probability, highlights
```

"Save to history" calls `POST /api/checks`, which runs the same analysis, masks OTPs and account numbers (`services/privacy.py`) and stores the result. A TTL index deletes it after 90 days (`db.py`).

## 2. Techniques used, and where

### Data (`backend/ml/data/`, `backend/ml/templates.py`)

| Technique | File | Notes |
|---|---|---|
| Real labelled SMS: UCI SMS Spam Collection (CC BY 4.0) | `ml/data/uci.py` | English, UK/Singapore, 2011, generic spam vs ham |
| Out-of-domain test set: all-scam-spam (Apache-2.0) | `ml/data/scamspam.py` | email-like text, only used for testing |
| **Synthetic** Indian scam and legit messages from templates | `ml/templates.py`, `ml/data/synthetic.py` | generator 2.1: 14 categories (new: `digital_arrest`), slot filling (names, amounts, banks, links) |
| Template-level split | `ml/data/synthetic.py` | templates are split by index into train / val / test, so test messages come from templates the model never saw |
| Dataset manifest with hashes and licences | `ml/data/registry.py`, `data/manifest.json` | every training run records which data it used |
| Hand-written regression set, dev + holdout | `tests/data/handwritten_messages.jsonl`, `ml/regression.py` | 59 messages written by hand (not real); holdout scored once |
| Real-message tooling (no data yet) | `ml/realworld.py`, `data/realworld/README.md` | consent rules, auto-masking, evaluation only |

### Model (`backend/ml/`)

| Technique | File | Why |
|---|---|---|
| Text normalisation: lower-case, digit runs → **length-bucket** tokens | `ml/preprocess.py` (`normalize_buckets`) | an OTP (4–6 digits), a phone (10) and a UPI reference (12) look different to the model, but the exact digits don't matter. Length-preserving, so highlight offsets still match the original text |
| TF-IDF word 1–2-grams + char_wb 3–5-grams | `ml/features.py` | words catch phrases ("collect request"); character n-grams survive typos, Hinglish spellings and look-alike links |
| Logistic regression, `class_weight=balanced` | `ml/models.py` | fast (~2 ms), small (~2 MB), exactly explainable |
| Sigmoid calibration with **GroupKFold** by template | `ml/models.py` | probabilities you can read as "how likely"; grouping stops near-duplicate messages from sitting in both calibration folds |
| Multinomial logistic regression for the scam category | `ml/models.py` | 14 classes, trained on synthetic labels only |
| Explanations = coefficient × TF-IDF value per n-gram | `app/services/classifier.py` | spread over the characters each n-gram covers, merged into phrases |
| Operating points chosen on validation | `ml/evaluate.py`, `ml/train.py` | Suspicious cut-off: highest score with val recall ≥ 0.95; Scam cut-off: lowest score with val precision ≥ 0.97 |
| Uncertain band (abstention) | `ml/train.py`, `app/services/analyzer.py` | if P(scam) is in the band and no rule or report backs either way, the answer is "We can't tell" |
| Learned score combiner (B7) | `ml/fusion.py`, `analyzer.fuse_learned` | see §3 |

Research-only (not shipped): 5-fold CV grid search and a corrected resampled t-test (`ml/tuning.py`, `ml/analysis.py`), and a DistilBERT comparison (`ml/transformer.py`).

### Rules (`backend/app/services/rules.py`, `urls.py`, `upi.py`)

| Rule | Weight | Notes |
|---|---|---|
| `asks_secret`: OTP / PIN / CVV / password | 0.40 | not fired when negated ("never share your OTP") or for a harmless recipient (driver, delivery partner) — those become a short caution note instead |
| `upi_collect`: collect request / "PIN to receive money" | 0.35 | a plain "you have a collect request" is a caution note, not a red flag |
| `extortion`: pay or I leak your video (English, Hinglish) | 0.30 | |
| `threat`: arrest, police, CBI, legal action (incl. Devanagari) | 0.25 | |
| `app_install`: APK, AnyDesk, screen sharing | 0.25 | |
| `risky_link` | 0.25 / 0.15 | from the link checker (high / medium) |
| `personal_upi` | 0.20 / 0.10 | from the UPI checker |
| `impersonation`, `money_lure`, `fee_first`, `non_official_sender` | 0.15 each | |
| `urgency` | 0.12 | |
| `prize_hype`: "You won" with emoji / caps | 0.10 | |
| `format_anomaly` | 0.08 | |

- **Negation** (`rules.negated`) looks for "not / never / don't / mat / nahi / kabhi nahi / मत / नहीं" in the same sentence, before the match or inside it ("OTP kisi ko mat batayein"). A "but / only / sirf / lekin" in between cancels it ("don't worry, just share the OTP" still fires).
- **Safety floor** (`analyzer.SAFETY_FLOOR_RULES`): if `asks_secret`, `upi_collect`, `app_install`, `prize_hype` or `extortion` fires, the verdict is at least Suspicious, whatever the score. These are things a legitimate sender never does.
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

v2.1.0 uses a **learned combiner** (`ml/fusion.py`): a logistic regression on `[logit(p), one 0/1 column per rule]`.

- **Fitting:** it is fitted on the **validation** split. The base model never saw that split, so the model's probabilities there are honest.
- **Rare rules:** a rule needs at least 20 hits on validation to get a learned weight. Rarer rules (e.g. `prize_hype`, `extortion`) keep their hand weight and are added with noisy-OR, as are community reports.
- **Comparison:** to compare it fairly with noisy-OR on the same data, the combiner's validation scores are **5-fold out-of-fold**.
- **Selection rule, written before looking at test:** use the learned combiner only if its validation log-loss is lower **and** its PR-AUC is at least as high.

It won on validation (log-loss 0.138 → 0.045), so it ships. On test it is **better** on synthetic data and **worse** on real UCI recall (0.938 → 0.906) and on out-of-domain spam. The likely reason is that the validation split is mostly synthetic, so the weights fit synthetic messages. The cut-offs chosen on validation became 85/86, so the Suspicious band is almost empty; most "Suspicious" verdicts now come from the safety floor. This trade-off is in the model card, and it is the first thing to revisit with real data.

## 4. How it is evaluated

- **Splits:**
  - train is used to fit
  - val is used to choose the threshold, cut-offs, uncertain band, number mode and fusion
  - test is scored once
  - synthetic splits are by template
- **Test sets:** synthetic (held-out templates), UCI (real) and all-scam-spam (real, out-of-domain).
- **Metrics:**
  - precision / recall / F1 at the chosen threshold (accuracy would mislead at 13% spam)
  - PR-AUC and ROC-AUC
  - confusion matrix
  - Brier score and ECE for calibration
  - coverage and selective accuracy for abstention
- **Full-system metrics:** the same numbers for the whole system (model + rules + fusion), counting a message as flagged if it is Suspicious or Scam.
- **Hand-written regression set:**
  - 59 messages; pass/fail rules in `ml/regression.py`, e.g. the collect-request message R07 may be Suspicious but must never be Scam
  - dev was used while fixing; holdout was written first and scored once at the end (17/24 → 22/24)
  - `tests/test_realworld_messages.py` asserts the dev guarantees in CI
- **Real messages:** `python -m ml.realworld eval` once consented messages exist. None exist yet.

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

- **No real Indian messages:** nothing has been evaluated on real Indian user messages. The Indian training data, and the category labels, are synthetic. The hand-written regression set was written by the same person who wrote the rules, so it is optimistic.
- **Learned combiner:** its weights come from mostly synthetic validation data, and it lowered real UCI recall and out-of-domain recall (§3).
- **Abstentions:** 7 of 33 hand-written legit bank/UPI alerts get "We can't tell" instead of Safe.
- **Out-of-domain text:** email-style spam is detected poorly (ROC-AUC 0.46, no better than chance).
- **Hand-made lists:** the official domain and PSP handle lists are hand-maintained and incomplete. NPCI's list could not be downloaded from the build sandbox.
- **Rules:** they are regexes. A scammer who avoids the exact words, or writes in another language or script, gets past them.
- **Community reports:** they can still be gamed by three accounts that are a day old.
- **Client IP:** depends on `TRUSTED_PROXY_HOPS` matching the host's proxies (4 today), and callers who skip the website and call Render directly can forge it, which gets them past the per-IP limits (§5).
- **One seed per run:** there are no bootstrap confidence intervals; with 24 holdout messages one message is ±4 percentage points.

## Interview questions (short answers)

1. **What does ScamShield do?** It takes an SMS or WhatsApp message and says Safe, Suspicious, Scam or "can't tell". It shows why (highlighted words and red flags) and what to do.
2. **Why TF-IDF + logistic regression and not a transformer?** Scam SMS are short and use loud keywords. The linear model is about 2 ms per message, about 2 MB, exactly explainable and fits Render's 512 MB. I measured DistilBERT: it ranked slightly better but had lower F1 at its threshold, used about 1 GB of RAM and missed the same Hinglish messages.
3. **Why both word and character n-grams?** Words catch phrases; character n-grams handle typos, Hinglish spellings and look-alike links.
4. **What is char_wb?** Character n-grams taken only inside word boundaries, so they don't mix the end of one word with the start of the next.
5. **Why replace digits?** Exact numbers don't generalise. v2.0.0 replaced every digit with 0, which made a long legit amount look like a scam amount. v2.1.0 replaces a digit run by its length bucket (OTP-like, phone-like, reference-like); I chose that on validation.
6. **What is calibration and why do you need it?** It makes the predicted probability match the real frequency. The API shows a probability, so it has to mean something. I use sigmoid calibration and measure it with ECE and the Brier score.
7. **Why GroupKFold for calibration?** Messages from one template are near-duplicates. With random folds they leak across folds, and calibration got worse (val ECE 0.050 → 0.123).
8. **How did you choose thresholds?** On validation only, from two targets: Suspicious keeps recall ≥ 0.95, and Scam keeps precision ≥ 0.97.
9. **Why PR-AUC and not accuracy?** Only about 13% of messages are spam, so a model that always says "ham" has 87% accuracy. PR-AUC focuses on the positive class.
10. **What is the uncertain band?** The range of probabilities where the model was often wrong on validation. Inside it, with no rule or report backing either way, the app says "We can't tell" instead of guessing.
11. **What is selective accuracy?** Accuracy on the messages the system did answer; coverage is the share it answered. There is a trade-off between the two.
12. **How do rules and the model combine?** A logistic regression on the model's logit and the rule flags, fitted on validation. It replaced a hand-weighted noisy-OR because it won on validation log-loss.
13. **Why fit the combiner on validation, not train?** On train the model's probabilities are over-confident, because it has seen those messages. Validation probabilities are realistic.
14. **Did the learned combiner help?** It did on validation and on synthetic test. It hurt real UCI recall (0.938 → 0.906) and out-of-domain recall. I kept it because my selection rule said so, and I documented the cost.
15. **What is the safety floor?** Some red flags never appear in genuine messages: asking for your OTP, "enter PIN to receive money", "install AnyDesk". If one fires, the verdict is at least Suspicious.
16. **How do you handle "Never share your OTP"?** Negation detection in the same clause, including Hindi/Hinglish words like "mat" and "nahi". A following "but / just / sirf" cancels the negation.
17. **How do you know the rules aren't overfitted to your examples?** The holdout set was written before any fix and scored once at the end: 17/24 → 22/24. It is still hand-written by me, so it is optimistic.
18. **What is in the synthetic data and how do you stop leakage?** Templates with slots (bank, amount, link). The split is by template, so test templates are unseen.
19. **What real data do you have?** The UCI SMS Spam set (UK/Singapore, 2011) and an out-of-domain email-spam set. No real Indian messages yet; there is a consent-based collection tool.
20. **What is your biggest weakness?** No real Indian evaluation data. Every Indian-specific number is on synthetic or hand-written text.
21. **How are explanations computed?** For a linear model, coefficient × feature value is that n-gram's exact contribution to the log-odds. I spread it over the characters it covers and merge them into phrases.
22. **How do community reports avoid abuse?** A report needs 3+ reporters with accounts older than 24 h, demo reports never count, there are 10 reports a day per user, admins can hide entries, and others see only links and UPI IDs.
23. **How do you find the client IP behind proxies?** Count trusted proxies from the right of `X-Forwarded-For`, never trust the leftmost entry, and verify after deployment with a debug endpoint.
24. **How does the rate limiter avoid running out of memory?** It uses a TTL cache with a size cap: old entries expire and the number of keys is bounded.
25. **What happens when MongoDB is down?** The app still starts, health says "degraded", database errors return 503, and checks without saving keep working.
26. **How do you revoke JWTs without a session table?** A per-user token version in the JWT; bump it to invalidate all old tokens.
27. **What do you store about users?** Name, email and bcrypt hash. Saved checks have OTPs and account numbers masked and are deleted after 90 days. Users can export or delete everything.
28. **How is the free-tier cold start handled?** A health ping on load, a "waking up" banner after 3 s, and retrying a proxy timeout. No keep-alive pinger, because free hours are shared.
29. **How is the link checker built?** The Public Suffix List gives the real domain, which is compared with official domains (edit distance for look-alikes). It also checks punycode, IPs, shorteners, cheap TLDs and free hosting. A brand name alone is only medium.
30. **How would you improve the model next?** Collect consented real messages, evaluate on them, re-fit the combiner on real validation data, then try a multilingual model (MuRIL or IndicBERT) as a second stage for the "can't tell" cases.
31. **How do you make results reproducible?** Locked dependencies (pip-compile), a dataset manifest with hashes, run folders with config, environment and metrics, and a model card saved next to each artifact.
32. **How is it tested?** About 200 backend tests (API, rules, ML, security, regression set), 30 frontend tests, a Playwright end-to-end journey, and CI with ruff, oxlint, npm audit and a Docker build.
33. **Why is the Suspicious band so narrow in v2.1.0?** The learned combiner's scores are very confident, so the validation-chosen cut-offs ended up next to each other (85/86). Suspicious now comes mostly from the safety floor. I'd revisit this with real data.
34. **What would change for scale?** Redis for rate limits, more API replicas (the model is stateless), drift monitoring on score distributions and abstention rate, and a feedback loop from users.
