# Screenshot reader on made-up phone screenshots

SYNTHETIC: 4 messages per language (`frontend/scripts/ocr-messages.json`), each drawn as a chat screenshot in three ways and read through the
website by `frontend/scripts/ocr-check.cjs`. The filter for clocks and phone numbers was corrected with these same pictures, so real screenshots,
with other fonts, wallpapers and photos of screens, will read worse.

| Language | Characters right: light | dark | small, compressed | Same answer as the typed text |
|---|---|---|---|---|
| English | 99.8% | 99.8% | 99.8% | 12 of 12 |
| Hindi | 98.9% | 97.9% | 99.2% | 12 of 12 |
| Bengali | 99.7% | 98.3% | 99.7% | 11 of 12 |
| Marathi | 99.6% | 99.6% | 97.5% | 12 of 12 |
| Telugu | 97.1% | 98.5% | 98.0% | 12 of 12 |
| Tamil | 99.6% | 99.9% | 99.8% | 12 of 12 |
| Gujarati | 97.9% | 97.7% | 99.3% | 12 of 12 |
| Urdu | 89.1% | 90.8% | 93.4% | 12 of 12 |
| Kannada | 99.1% | 99.6% | 98.6% | 12 of 12 |
| Odia | 92.9% | 93.8% | 95.8% | 10 of 12 |
| Malayalam | 97.1% | 97.7% | 97.5% | 12 of 12 |
| Punjabi | 99.6% | 99.6% | 99.7% | 12 of 12 |
| All | 97.3% | 97.7% | 98.1% | 141 of 144 |
