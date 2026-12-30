"""Mask secrets in message text before it is saved (B11).

Analysis always runs on the original text; only the stored copy is masked. Masks keep the
length (each masked character becomes "•"), so the highlight offsets saved with the result still
line up. Phone numbers, UPI IDs and links are kept: they are what a user wants to look up or report.
"""
from __future__ import annotations

import re

from .identifiers import extract

MASK = "•"
SECRET_WORDS = r"(otp|one[- ]time|code|pin|passcode|password|cvv|verification)"
# a 4-8 digit number within ~40 characters of a secret word (either side)
OTP_NEAR = [
    re.compile(SECRET_WORDS + r"\b[^.\n]{0,40}?(?<![\d,.])(\d{4,8})(?![\d,])", re.I),
    re.compile(r"(?<![\d,.])(\d{4,8})(?![\d,])[^.\n]{0,40}?\b" + SECRET_WORDS, re.I),
]
# card / account fragments: XX1234, **1234, a/c 1234567, card ending 1234
FRAGMENT = re.compile(r"(?:(?:x{2,}|\*{2,})\s?(\d{3,6}))|(?:(?:a/c|acct|account|card)(?: no\.?| number| ending(?: in)?)?\s*:?\s*(\d{4,18}))", re.I)
LONG_DIGITS = re.compile(r"(?<!\d)\d{9,}(?!\d)")  # UPI refs, account numbers, Aadhaar-like numbers


def mask_secrets(text: str) -> str:
    chars = list(text)
    keep = [(i["start"], i["end"]) for i in extract(text) if i["kind"] in ("phone", "upi", "email", "url", "upi_link")]

    def kept(s: int, e: int) -> bool:
        return any(s < ke and e > ks for ks, ke in keep)

    def blank(s: int, e: int) -> None:
        if not kept(s, e):
            for k in range(s, e):
                if chars[k].isdigit():
                    chars[k] = MASK

    for rx in OTP_NEAR:
        for m in rx.finditer(text):
            g = 2 if rx is OTP_NEAR[0] else 1
            blank(m.start(g), m.end(g))
    for m in FRAGMENT.finditer(text):
        g = 1 if m.group(1) else 2
        blank(m.start(g), m.end(g))
    for m in LONG_DIGITS.finditer(text):
        blank(m.start(), m.end())
    return "".join(chars)


def mask_result(result: dict, masked: str) -> dict:
    """Re-cut span texts from the masked message so no stored field keeps the secret."""
    for sp in result.get("spans", []):
        sp["text"] = masked[sp["start"]:sp["end"]]
    return result
