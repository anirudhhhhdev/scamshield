"""Does the message only send you to your own bank branch, a public office or the official app?

A scam needs a way to reach you or your money: a link, a number, a reply, a code, a payment. "KYC is due, visit
your home branch" has none, yet the model flags it because it learned "KYC" as a scam word. When nothing but the
model (or plain urgency) speaks against such a message, the analyzer says "uncertain" instead of "scam". It never
says "safe": the sender can still be false, so the advice is to go there yourself.
"""
from __future__ import annotations

import re

_PLACE = re.compile(
    r"\b(?:visit|at|to|from|in|meet|any|nearest|apni|apne)\s+(?:[a-z]+\s+){0,3}?"
    r"(?:branch|(?:post|college|accounts?|municipal|placement|hod)\s+office|(?:service|care|bill)\s+(?:cent(?:re|er)|counter))\b"
    r"|\b(?:in|on|from|via|through|using|under)\s+(?:the\s+|your\s+|our\s+)?(?:official\s+)?(?:\w+\s+){0,2}app\b"
    r"|\bmy\s?(?:jio|orders|airtel)\b", re.I)
# anything that gives a stranger a way in
_CHANNEL = re.compile(
    r"https?|www\.|\d{7,}|\blinks?\b|\bclick|\btap\b|\bhere\b|\b(?:web)?site\b|\bre?ply\b|\bte?xt\b|\bmsg\b|\bsms\b"
    r"|\bwhat'?s\s?app\b|\btelegram\b|\bcontact\b|\bdial\b|\bcall\b|\be-?mail\b|\bdownload|\binstall|\b(?:log|sign)[ -]?(?:in|on)\b"
    r"|\bsend\b|\btransfer\b|\bshare\b|\bprovide\b|\benter\b|\btell\b|\botp\b|\bpin\b|\bpassword\b|\bcvv\b|\bfee\b|\bdeposit\b"
    r"|\binvest|\bearn|\bprofit|\bprize\b|\bwon\b|\bgift\b|\breward|\brequest\b|\baccept\b|[:>]\s*$", re.I)
WEAK_FLAGS = frozenset({"urgency"})


def only_own_place(text: str, identifiers: list, hits: set[str]) -> bool:
    return not identifiers and hits <= WEAK_FLAGS and bool(_PLACE.search(text)) and not _CHANNEL.search(text)
