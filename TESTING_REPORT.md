# Testing report

Run on 30 December 2026 for model 2.3.0; suites repeated on 31 December with the three new features and on 1 January 2027 with two fixes. Only tests that were really run are listed. Live-site checks after the release are in
[section 6](#6-live-site).

## 1. Automated suites

| Suite | Command | Result |
|---|---|---|
| Backend tests | `cd backend && python -m pytest -q` | PASS, 308 tests |
| Backend style | `cd backend && ruff check .` | PASS |
| Website tests | `cd frontend && npm test` | PASS, 55 tests |
| Website types, style, build | `npx tsc -b`, `npx oxlint --deny-warnings`, `npm run build` | PASS |
| Browser tests (real API, database and Chromium) | `bash e2e/run_e2e.sh` | PASS, 8 tests |
| Accessibility (axe-core, WCAG 2.1 A and AA) | `node frontend/scripts/a11y-audit.cjs` | PASS, 30 page views at desktop and phone size, 0 problems |
| Vulnerable packages | `npm audit`, `pip-audit` | PASS, none known |
| Production image | `docker build backend` | PASS (in a sandbox copy with an extra certificate for the proxy) |
| Secrets in the repository | pattern search over all files | PASS, only placeholders |

## 2. Machine learning

| Test | Expected | Actual | Result |
|---|---|---|---|
| Model loads | Card and file belong together | Version 2.3.0 loaded | PASS |
| Card or file missing or mismatched | Clear refusal | Refused, API answers 503 | PASS |
| Text cleaning | Same length, numbers become length tokens | As expected | PASS |
| Important words (OTP, UPI, KYC, bank, "not") | Kept as features | Kept | PASS |
| Training and test data | No test message copied from training | None exact; 18 UCI rows differ only in numbers or spacing | PASS, noted in [data README](backend/data/README.md) |
| Cut-offs | Mistake limits hold on validation data | They hold | PASS |
| Hand-written development messages | At least 33 of 35 | 33 of 35 | PASS, 2 known failures |
| Hand-written held-out messages | At least the old 22 of 24 | 23 of 24 | PASS |
| Real scam SMS flagged | More than the old 35.2% | 85.5% (85.7% before 1 January 2027) | PASS |
| Real normal SMS flagged | No more than the old 3 of 92 | 8 of 92 | **FAIL**, accepted and documented |
| UCI classifier F1 | No worse than 0.979 | 0.924 | **FAIL**, accepted and documented |
| Genuine-looking Indian messages (synthetic) flagged | No more than 10.6% | 15.4% (16.9% before 1 January 2027) | **FAIL**, accepted and documented |
| Scams in Indian scripts flagged (blind translated test, synthetic) | More than the old 22.7% | 64.4% | PASS |
| Normal messages in Indian scripts flagged (same test) | No more than the old 0% | 5.1% | **FAIL**, accepted and documented |
| Results on the English test sets | Unchanged | Unchanged | PASS |
| Calibration error | Low on every test set | 0.027 (UCI) to 0.217 (other domain) | PARTIAL, so the site shows a "risk score" |

The four accepted failures are the price of catching far more real scams. Lowering them needs genuine Indian messages.

## 3. API

| Test | Expected | Actual | Result |
|---|---|---|---|
| Health check | `ok` | `ok` | PASS |
| Empty text, spaces only, missing text, a number | 422 | 422 | PASS |
| 2,000 characters / 2,001 characters | accepted / 422 | 200 / 422 | PASS |
| Broken JSON | 422 without internal details | 422 | PASS |
| 100 KB request | 413 | 413 | PASS |
| HTML and emoji or null characters in the text | Treated as plain text | 200 | PASS |
| Too many requests | 429 with waiting time | 429 | PASS |
| Model cannot be loaded | Health `degraded`, checks 503 | As expected | PASS |
| Database down, message with a link | Still checked | **503 at first**, 200 after the fix | PASS after fix |
| Security headers | Present | Present | PASS |
| Message text in the logs | Never | Not found | PASS |
| Memory with a 512 MB limit | Below 512 MB | 158 MB after 300 checks, 8 at a time | PASS |

## 4. Website and whole journey

| Test | Expected | Actual | Result |
|---|---|---|---|
| Landing page | Checker, how it works, features, safety advice, footer | Shown | PASS |
| Send a scam message | Loading state, then result, reasons, advice, disclaimer | Shown | PASS |
| API error or slow start | Clear message, "waking up" banner | Shown | PASS |
| Telugu lottery scam, then a personal Telugu message | "Potential scam", then "Uncertain" | Same | PASS |
| Screenshot of a scam | Read in the browser, checked, no picture sent | Same | PASS |
| Screenshot reader, 144 made-up pictures in 12 languages | Same answer as the typed text | 141 of 144 | PARTIAL |
| Help page | Steps, 1930 link, complaint text copied, nothing sent | Same | PASS |
| Phone width (375 px) | No sideways scrolling | None on 12 pages | PASS |
| Browser security rules | No blocked resources | None on the pages tested | PASS |
| Sign up, save, history, report, sign out | Works from start to end | Works | PASS |

## 5. Problems found and fixed

| Problem | Fix |
|---|---|
| E-mail addresses were read as UPI IDs | New e-mail finder and checker, with tests |
| Model 2.2.0 flagged a third of genuine-looking Indian messages | Not released; more varied training data in 2.3.0 |
| First 2.3.0 cut-offs flagged too many normal SMS | Stricter targets, chosen on validation data |
| A message with a link failed while the database was down | Community reports are skipped after 1.5 seconds |
| The website kept its first request open forever | It now reads the answer to the end |
| The model page crashed on the new model card | Page updated, test added |
| A flagged message could be described as "similar to personal messages" | The type is only shown when it fits the result; test added |

| A genuine Hindi "do not share your OTP" was called a scam | "Do not" is now understood in all eleven languages; test added |
| A message of 2,000 digits with one Indian letter took 6 seconds to check | Slow pattern rewritten, well under a second now; test added |
| The text reader lost digits in Hindi pictures | English letters and digits are read together with the chosen language |

**Not tested:** real phone screenshots, word lists by native speakers, real reset e-mails and real Google Safe Browsing answers (no keys), iPhones and Safari, heavy traffic, screen readers by hand.

## 6. Live site

Checked on 30 December 2026 after the release (commit `b136aad`), on https://scamshield-anirudh-ed2c.vercel.app and its API.

| Test | Expected | Actual | Result |
|---|---|---|---|
| Deployments | Site and API run the merged commit | Both do | PASS |
| Model version | 2.3.0 | 2.3.0 | PASS |
| Five made-up scams: KYC SMS, WhatsApp job, UPI collect, phishing e-mail, digital arrest | Flagged | All "Potential scam" | PASS |
| Bank OTP alert, personal message, shop offer | Not flagged | All "Likely legitimate" | PASS |
| Empty, too long, 100 KB | 422, 422, 413 | Same | PASS |
| Look-alike e-mail, UPI ID and link; official bank site | Medium or high risk; low | medium, high, high; low | PASS |
| Demo login, account, history, insights, reports | 200 | 200 | PASS |
| Security headers on site and API | Present | Present | PASS |
| Landing page check in a real browser, also at 375 px | Result, reasons, disclaimer, no sideways scrolling | Same | PASS |
| Browser tests on `main` in GitHub Actions | Pass | Pass | PASS |
| Model page | Opens | Opens in a normal browser (checked by the owner on 31 December 2026). Automated browsers are stopped by Vercel's bot check | PASS (manual) |
| Sign in, save a check, find it in history, delete it, insights, reports (31 December 2026, through the website address) | All work | All work | PASS |

After the release of the screenshot check, Indian languages and help page (31 December 2026, commit `68c9574`):

| Test | Expected | Actual | Result |
|---|---|---|---|
| Made-up Telugu screenshot, read in a real browser on the live site | Read on the device, flagged, only text sent | "Potential scam"; the one request sent held 226 characters of text | PASS |
| Help page from the result, also at 375 px | 1930 link, message filled in, no sideways scrolling | Same | PASS |
| Telugu lottery scam; Hindi "do not share your OTP"; English KYC scam; bank OTP alert | Flagged; uncertain; flagged; legitimate | Same | PASS |
| Browser tests on `main` in GitHub Actions | Pass | Pass | PASS |
| API health, demo sign-in | `ok`, 200 | `degraded`, 503: the database refuses the API's login | **FAIL**, began before this release; fixed by the owner on 1 January 2027 |
| After the fix, 1 January 2027, through the website address: health, sign-up, sign-in, save, history, insights, reports, export, delete check, delete account, demo | All work | All work; the temporary test account was deleted | PASS |
