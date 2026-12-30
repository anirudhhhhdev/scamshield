# Real messages (consent-based, private)

This folder is for a small set of **real** SMS / WhatsApp messages used only to *evaluate*
ScamShield. `messages.jsonl` is git-ignored and must never be committed or uploaded.

**Status (30 Dec 2026): empty.** No real messages have been collected yet.

## Why it is still needed

Since December 2026 the model trains on real scam SMS reported by the public (see [../README.md](../README.md)). What no public dataset
offers with a clear licence is **genuine** Indian messages: bank alerts, courier updates, shop offers. Without them, false alarms on such
messages can only be measured on synthetic text. A few hundred collected with consent would fix that.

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
python -m ml.realworld eval --tag v2.3.0         # writes experiments/results/realworld-v2.3.0-<time>/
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
