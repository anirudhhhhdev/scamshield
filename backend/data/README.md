# Data

Downloaded raw files (`raw/`) and regenerated CSVs (`processed/`) are **not committed**. The committed files are:
- `manifest.json`: source URL, licence, sha256 hashes and row counts for each dataset
- `../ml/data/*.py`: the loaders that rebuild everything

```bash
cd backend
python -m ml.data.registry                 # build every dataset
python -m ml.data.registry --only uci_sms_spam
```

## Common schema (`ml/data/schema.py`)

| Field | Type | Meaning |
|---|---|---|
| `text` | str | Raw message |
| `label_binary` | 0/1 | 1 = scam / spam |
| `category` | str or empty | One of the 14 ScamShield categories. **Empty for every real dataset**: none of them has these labels, so none are invented. |
| `source` | str | Dataset name |
| `split` | train / val / test | Fixed split (see each dataset below) |
| `group` | str | Rows with the same group never cross splits (template id for synthetic rows) |

## Datasets

| Name | Kind | Source | Licence | Rows | Scam / normal | Used for |
|---|---|---|---|---|---|---|
| `reported_sms` | real | [rasheq/scam-shield-sms](https://huggingface.co/datasets/rasheq/scam-shield-sms) | CC BY 4.0 as declared by the publisher | 10,302 | 9,411 / 891 | train / val / test |
| `reported_email` | real | same | same | 4,486 | 1,980 / 2,506 | train / val / test |
| `uci_sms_spam` | real | [UCI SMS Spam Collection](https://archive.ics.uci.edu/dataset/228/sms+spam+collection), Almeida & Hidalgo 2011 | CC BY 4.0 | 5,159 (5,574 raw) | 642 / 4,517 | train / val / test |
| `synthetic_in` | **synthetic** | `ml/data/synthetic.py` (generator 2.1, seed 42) | MIT (this repo) | 10,364 | 5,920 / 4,444 | train / val / test |
| `ushaar_ai_written` | **synthetic** | [Kalv/ushaar-sms-scam](https://huggingface.co/datasets/Kalv/ushaar-sms-scam) | CC BY 4.0 | 5,788 | 2,167 / 3,621 | train / val / test |
| `indic_ai_written` | **synthetic** | [Ridham115/indian-scam-sms-synthetic-audited](https://huggingface.co/datasets/Ridham115/indian-scam-sms-synthetic-audited) | CC BY 4.0 | 1,580 | 797 / 783 | test only |
| `bengali_sms` | real and written by its author | [shariul-islam/bengali-sms-smishing-dataset](https://huggingface.co/datasets/shariul-islam/bengali-sms-smishing-dataset) | MIT | 2,434 in Bengali letters | see below | word lists only, never the model |
| `translated/` | **synthetic**, machine-translated | `ml/data/translate.py` | CC BY 4.0, as the originals | 306 practice, 900 test | half / half | word lists only, never the model |
| `lookalike_pairs` | **synthetic** | `ml/data/pairs.py` | MIT (this repo) | 1,902 | 690 / 1,212 | tried for 2.4.0, which was not released |
| `all_scam_spam_short` | real | [FredZhang7/all-scam-spam](https://huggingface.co/datasets/FredZhang7/all-scam-spam) | Apache-2.0 | 8,389 | 3,591 / 4,798 | test only |

## Quality checks

From `python -m ml.data.audit` ([saved run](../../experiments/results/data-audit-20261230-140133/summary.md)), after the loaders cleaned the data:

| Name | Missing text | Missing label | Exact duplicates | Rows with the same letters as another row | Test rows with the same letters as a training row |
|---|---|---|---|---|---|
| `reported_sms` | 0 | 0 | 0 | 0 | 0 |
| `reported_email` | 0 | 0 | 0 | 0 | 0 |
| `uci_sms_spam` | 0 | 0 | 0 | 74 | 18 |
| `synthetic_in` | 0 | 0 | 0 | 3,455 | 0 |
| `ushaar_ai_written` | 0 | 0 | 0 | 0 | 0 |
| `indic_ai_written` | 0 | 0 | 0 | 12 | 9 |
| `all_scam_spam_short` | 0 | 0 | 0 | 1,336 | 724 |

"Same letters" ignores numbers, spaces and punctuation. Without the overlapping test rows the system flags 89.0% of UCI spam instead of
90.6%; the other sets change by at most one percentage point. Classes are balanced by weighting, not by copying rows.

### `reported_sms` and `reported_email`
- Scams reported by the public and phishing e-mails, collected by several research groups and combined by the publisher. Please credit:
  Agarwal, Papasavva, Suarez-Tangil and Vasek (2025), *Fishing for Smishing*, ACM IMC; Mishra and Soni (2022), *SMS Phishing Dataset*,
  Mendeley Data; Nahapetyan et al. (2024), IEEE S&P; the Nazario phishing corpus; Metsis et al. (2006), Enron-Spam.
- The publisher declares CC BY 4.0. The licence of each original source could not be confirmed, so the data is downloaded by script and
  never committed. If a source objects, remove these two loaders and retrain.
- The source hid links, numbers and addresses behind tags such as `<URL>`. The loader removes the tags, otherwise the model would learn
  the tags. Link checks therefore cannot help on this test set.
- Some labels are wrong, according to the publisher. The normal e-mails are from 2000 to 2002 and the scams from 2015 to 2025, so e-mail
  scores are optimistic.

### `ushaar_ai_written` and `indic_ai_written`
- Written by AI models, by two different authors. They contain genuine-looking bank, tax and courier messages, which real data lacks.
- `indic_ai_written` is never used for training. It is no longer a blind test: its result for the unreleased v2.2.0 led to adding
  `ushaar_ai_written`.

### `bengali_sms`
- SMS from Bangladesh, some collected and some written by the dataset's author, so it is not purely real data. Scams there differ from Indian
  ones (bKash instead of UPI). It is the only labelled set in an Indian script with a clear licence that I found.
- Its train and validation parts were used while writing the word lists in `app/services/indic.py`. Its test part was scored only at the end.

### `translated/practice.csv` and `translated/test.csv`
- **Synthetic twice over:** AI-written English messages, put through a translation model (MADLAD-400 3B, Apache-2.0) into Telugu, Tamil, Kannada,
  Malayalam, Marathi, Gujarati, Punjabi, Odia and Urdu. They contain translation mistakes, and nobody who speaks the languages has checked them.
- Originals: `ushaar_ai_written` (Kalv/ushaar-sms-scam) for practice and `indic_ai_written` (Ridham115/indian-scam-sms-synthetic-audited)
  for the test, both CC BY 4.0. **Changes made:** a selection was translated and repeated sentences were removed.
- The test file was created after the word lists were finished and was not read before it was scored.

### `synthetic_in`
- Messages are built from hand-written templates in English and romanised Hindi, covering 14 categories. Slots are filled with banks, amounts, names, UPI handles and URLs, and typo/casing noise is added.
- **Split by template:** index % 4 == 3 goes to test, index % 8 == 1 goes to val, everything else to train. Test wordings never appear in training.
- These are not real messages. They encode what the author believes Indian scam SMS look like.

### `uci_sms_spam`
- English SMS from the UK and Singapore (around 2011). "Spam" includes plain marketing, which ScamShield would call *promotional*, not *scam*.
- Exact duplicates (ignoring case and whitespace) are removed **before** the stratified 70/15/15 split (seed 13), so no message appears in two splits.

### `all_scam_spam_short`
- The source mixes 43 languages and is mostly lower-cased, space-tokenised email (Enron, SpamAssassin). We keep rows of at most 320 characters and drop any row whose text also occurs in UCI.
- It is used only as a stress test that is clearly outside the target domain.

## Considered but not used
- `ucirvine/sms_spam` (Hugging Face): the same UCI corpus, and the HF card lists its licence as "unknown". We use the official UCI download instead.
- `gandharvbakshi/SMS-dataset-OTP-OTP_INTENT_Phishing`: Indian OTP/phishing SMS, MIT licence, but **gated**, so it could not be downloaded here. If you get access, add a loader. It would be the most relevant real test set.
- `itsG/smishing-synthetic`: synthetic, and no licence is stated.
