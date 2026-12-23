# Real messages (consent-based, private)

This folder is for a small set of **real** SMS / WhatsApp messages used only to *evaluate*
ScamShield. `messages.jsonl` is git-ignored and must never be committed or uploaded.

**Status (20 Dec 2026): empty.** No real messages have been collected yet.

## Public datasets checked (20 Dec 2026)

I searched Hugging Face for openly licensed, *real* Indian SMS scam data:

- `Ridham115/indian-scam-sms-synthetic-audited` and `bhavya2910/indian-scam-sms-synthetic-audited` are CC-BY-4.0 but **synthetic**, so they are not used as "real".
- `ucirvine/sms_spam` is the UCI SMS Spam Collection, which is already used (`real_uci` in `data/manifest.json`). It comes from the UK and Singapore, not India.
- `dbarbedillo/SMS_Spam_Multilingual_Collection_Dataset` is GPL and is machine-translated UCI data.

None of these is both real and Indian with a clear licence, so **none was added**. If you find one, record its URL, licence and download date in `data/manifest.json` before using it.

## Collecting messages: rules

1. **Only your own messages, or messages someone forwards to you after you asked.** Tell them what it is for ("testing my scam detector; I'll remove names and numbers; it stays on my laptop"), and only use it if they say yes.
2. Never collect from groups, screenshots of other people's chats, or social media posts.
3. Do not add OTP messages that are still valid, or messages about someone's health, legal case or money troubles.
4. Every message gets a `--source` note, for example "my phone, own message" or "forwarded by cousin, asked and agreed 21 Dec".
5. If someone asks for their message to be removed, delete its line from `messages.jsonl`.

## Commands

```bash
cd backend
python -m ml.realworld add                       # paste, check the masked text, label it
python -m ml.realworld eval --tag v2.1.0         # writes experiments/results/realworld-v2.1.0-<time>/
python -m ml.realworld export masked.jsonl
```

Masking is automatic and covers:

- OTPs and PINs near a code word
- card and account fragments
- long reference numbers
- phone numbers
- e-mails
- names after "Dear / from / to …"

**Masking is a heuristic. Read the masked text before you save it.**

This data is **not** used for training. If it ever is, the model card must say so, and the evaluation must use a different split.
