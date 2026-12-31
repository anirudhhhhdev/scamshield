# Waiting for the owner

The first item stops accounts, history, reports and the demo on the live site. Message checks, links, screenshots and the help page work without it.

| Item | Needed from the owner |
|---|---|
| **P0: the database refuses the API's login** (since 31 December 2026, between 20:43 and 21:13 UTC) | The database user must exist in Atlas and its password must match the one inside `MONGO_URI` on Render; steps in `../docs/DEPLOYMENT.md` section 1. Then `/api/health` must say `ok` |
| Database user maintenance and least privilege (A15) | Atlas access; steps in `../docs/DEPLOYMENT.md` section 1 |
| Password reset emails (A10) | Built and off. Needs a Brevo key and a verified sender (`../docs/DEPLOYMENT.md` section 3) |
| Google Safe Browsing (B8) | Built and off. Needs a Google API key (same section) |
| Genuine Indian messages (B6), to lower false alarms | The tool is built. Needs messages from people who agreed; see `../backend/data/realworld/README.md` |
| Main public GitHub account (A16) | Confirm `anirudhhhhdev` |

Not an owner task: NPCI's site refuses automated requests, so the UPI handle list (B9) has not been compared with the official one.
