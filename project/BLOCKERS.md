# Waiting for the owner

None of these stops the live site or the work in [NEXT_ACTIONS.md](NEXT_ACTIONS.md).

| Item | Needed from the owner |
|---|---|
| Database user maintenance and least privilege (A15) | Atlas access; steps in `../docs/DEPLOYMENT.md` section 1 |
| Password reset emails (A10) | Built and off. Needs a Brevo key and a verified sender (`../docs/DEPLOYMENT.md` section 3) |
| Google Safe Browsing (B8) | Built and off. Needs a Google API key (same section) |
| Genuine Indian messages (B6), to lower false alarms | The tool is built. Needs messages from people who agreed; see `../backend/data/realworld/README.md` |
| Main public GitHub account (A16) | Confirm `anirudhhhhdev` |

Not an owner task: NPCI's site refuses automated requests, so the UPI handle list (B9) has not been compared with the official one.
