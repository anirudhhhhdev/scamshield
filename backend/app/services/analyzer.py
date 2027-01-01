"""Combines the ML model, the rule engine and community reports into one verdict.

Risk score (learned combiner, `fuse_learned`; weights live in the model card, see ml/fusion.py)

    p     = scam probability from the model                                    (0..1)
    pc    = sigmoid(b + a * logit(p) + sum of the learned weights of the rules that fired)
    R_res = hand weights of the rules too rare to learn, capped at 0.6
    C     = 0 if fewer than 3 counted reporters, else min(0.6, 0.1 * n)
            where n = most counted reporters of any phone / UPI ID / URL in the message
            (counted = account >= 24 h old, not the demo account, identifier not hidden; B10)
    score = 100 * (1 - (1 - pc) * (1 - R_res) * (1 - C))

Model cards without a learned combiner (v2.0.0) use the older noisy-OR formula, `fuse`.

The Safe / Suspicious / Scam cut-offs are NOT constants in this file: they are operating
points chosen on the validation split by `python -m ml.fusion` and stored in the model
card (`operating_points`). One policy override: if a
SAFETY_FLOOR rule fires (asks for OTP/PIN, collect request, remote-access app) the verdict is
at least Suspicious. A second one: if Google Safe Browsing (optional, see safebrowsing.py) lists a
link in the message, the verdict is Scam.

Messages mostly in an Indian script (Hindi, Telugu, Tamil ...): the model never learned these, so its
number is ignored and the score comes from the word lists alone:
    score = 100 * (1 - (1 - w1) * (1 - w2) * ... * (1 - C)),  weights in indic.WEIGHTS
Such a message is flagged, or it is "uncertain" - it is never called safe.

Abstention ("insufficient confidence") - the verdict band is still computed, but
`status` becomes "insufficient_confidence" when the model should not decide:
    too_short        fewer than 3 words or 8 letters, and no rule / report evidence
    non_latin_script >30% of letters are non-Latin and no sign was found (or the script is not covered)
    native_mixed     Indian script, some signs but not enough to flag it
    mostly_url       >70% of the text is a link and the link checks found nothing risky
    own_place        only the model (or plain urgency) speaks against the message, and it only sends you to your own
                     branch, an office or the official app, with no link, number, code or reply (see own_place.py).
                     The score is then held just below `suspicious_score`
    uncertain_model  the score lies between "safe enough" and "suspicious" (from v2.2.0: from
                     `uncertain_score` up to `suspicious_score`). Older cards: the model probability is
                     inside `uncertain_band` and there is no rule or report evidence
"""
from __future__ import annotations

import math

from ml.preprocess import quality_signals
from ml.templates import CATEGORY_LABELS, SAFE_CATEGORIES, SCAM_CATEGORIES

from . import indic, rules, safebrowsing
from .classifier import ScamModel, get_model
from .own_place import only_own_place

MIN_WORDS = 3
MIN_LETTERS = 8
MAX_NON_LATIN = 0.30
MAX_URL_RATIO = 0.70
STRONG_RULES = 0.25

REASON_TEXT = {
    "too_short": "The message is too short to judge from its wording.",
    "non_latin_script": "Most of the text is in a script the model was not trained on (it knows English and romanised Hindi).",
    "native_none": "We found no scam signs, but our checks for {language} are basic, so we can't call it safe.",
    "native_mixed": "We found some warning signs, but not enough to call it a scam. Our checks for {language} are basic.",
    "mostly_url": "The message is mostly a link. Check the link itself on the UPI & Links page.",
    "own_place": "The wording is like many scams, but it only sends you to your own branch, an office or the official app, and we "
                 "found no link, phone number or payment request.",
    "uncertain_model": "The signs are mixed: too many for a normal message, too few to call it a scam.",
}

GENERIC_ADVICE = [
    "Never enter your UPI PIN to receive money. A PIN is only ever needed to send money.",
    "Banks, NPCI and government offices never ask for OTP, PIN, CVV or passwords by SMS, call or WhatsApp.",
    "If you lost money, call the national cyber fraud helpline 1930 immediately and file a complaint at cybercrime.gov.in.",
]
ABSTAIN_ADVICE = [
    "Treat it with caution: do not click links, share codes or pay until you have verified the sender through an official channel.",
    "Paste the full message (not just a fragment) for a better check.",
]
OWN_PLACE_ADVICE = [
    "Go there by yourself: open the app you already have, or visit the branch you know. Do not use a link or number that comes later.",
]
ADVICE = {
    "kyc_bank": ["Do not open the link. Check KYC status only inside your bank's official app or at a branch.",
                 "Call the number printed on the back of your debit card, not the number in the message."],
    "upi_collect": ["Decline the collect request in your UPI app. Receiving money never needs your PIN.",
                    "If a 'buyer' insists, stop the deal - genuine buyers simply send money."],
    "job_task": ["Real employers never ask for a registration or training fee.",
                 "'Prepaid tasks' that return a bonus are a trap - the next task always asks for more."],
    "lottery_prize": ["You cannot win a lottery you did not enter. Ignore and block the sender.",
                      "Never pay 'tax' or 'processing fee' to release a prize."],
    "loan_app": ["Use only lenders listed by RBI-regulated banks/NBFCs. Do not install APKs from links.",
                 "If an app threatens to share your photos, do not pay - report the app and call 1930."],
    "delivery_courier": ["Track parcels only on the courier's official website or the shopping app.",
                         "Couriers do not ask for small 'redelivery' payments through links."],
    "electricity_bill": ["Check your bill on your DISCOM's official app or website.",
                         "Electricity boards do not ask you to call a personal mobile number or install remote-access apps."],
    "otp_harvest": ["Do not forward any OTP or code - it lets someone else log in or pay as you.",
                    "If you already shared it, change your passwords and call your bank to block the account."],
    "investment_crypto": ["Guaranteed high returns are a warning sign. Check SEBI registration on sebi.gov.in.",
                          "Never pay a 'withdrawal tax' to release profits shown in an app."],
    "sextortion_threat": ["Do not pay - payment leads to more demands. Stop replying and keep screenshots.",
                          "Report it at cybercrime.gov.in or call 1930. Block the sender on every app."],
    "digital_arrest": ["There is no such thing as a 'digital arrest'. Police, CBI, customs and courts never arrest or "
                       "question people over a video call, and never ask you to transfer money for 'verification'.",
                       "Hang up, do not transfer anything, and call 1930 or your local police station directly."],
    "legit_transactional": ["Looks like a routine alert. If you did not make this transaction, contact your bank using its official app."],
    "promotional": ["Looks like marketing. You can block promotional messages with DND (text START 0 to 1909)."],
    "personal": ["Looks like a normal personal message."],
}


MIN_REPORTERS = 3


def community_component(n: int) -> float:
    """Unverified reports change the score only from MIN_REPORTERS independent reporters (B10)."""
    return 0.0 if n < MIN_REPORTERS else round(min(0.6, 0.1 * n), 3)


def rules_component(flags: list[dict]) -> float:
    return min(0.6, sum(f["weight"] for f in flags))


def fuse(p: float, R: float, C: float) -> float:
    """Noisy-OR risk in [0, 1] (v2.0.0 fusion, still used when the model card has no learned fusion)."""
    return 1 - (1 - 0.9 * p) * (1 - R) * (1 - C)


def residual_rules(hits: dict[str, float], learned: list[str] | dict) -> float:
    """Hand weights of rules the combiner could not learn (too rare on validation), capped at 0.6."""
    return min(0.6, sum(w for rid, w in hits.items() if rid not in learned))


def fuse_learned(p: float, hits: dict[str, float], C: float, fusion: dict) -> float:
    """B7 learned combiner (see ml/fusion.py): logistic regression on [logit(p), rule flags] fitted on
    the validation split, then noisy-OR with the residual rules and community reports."""
    q = min(max(p, 1e-4), 1 - 1e-4)
    z = fusion["intercept"] + fusion["model_logit_weight"] * math.log(q / (1 - q))
    z += sum(w for rid, w in fusion["rule_weights"].items() if rid in hits)
    pc = 1 / (1 + math.exp(-z))
    return 1 - (1 - pc) * (1 - residual_rules(hits, fusion["rule_weights"])) * (1 - C)


# Safety floor: these red flags are never compatible with a legitimate message (a bank never asks
# for your OTP, receiving money never needs a PIN, nobody legitimate needs AnyDesk on your phone),
# so when one fires the verdict is at least "Suspicious" whatever the model says.
# B4: the floor applies only to real asks - asks_secret / upi_collect no longer fire when the ask
# is negated ("never share your OTP") or a known-legitimate context (delivery partner, driver).
SAFETY_FLOOR_RULES = frozenset({"asks_secret", "upi_collect", "app_install", "prize_hype", "extortion"})


def verdict_for(score: float, ops: dict, hits: set[str] | frozenset[str] = frozenset()) -> str:
    if score >= ops["scam_score"]:
        return "Scam"
    if score >= ops["suspicious_score"] or hits & SAFETY_FLOOR_RULES:
        return "Suspicious"
    return "Safe"


def native_reasons(q: dict, verdict: str, hits: set[str], risky_ident: bool) -> list[str]:
    """An Indian-script message is flagged or left open; the checks are too basic to call one safe."""
    if verdict != "Safe":
        return []
    return ["native_mixed" if hits or risky_ident else "too_short" if q["n_words"] < MIN_WORDS else "native_none"]


def in_doubt(p: float, score: float, verdict: str, evidence: bool, ops: dict) -> bool:
    """Is this message in the zone where we should not pretend to know?"""
    if "uncertain_score" in ops:  # v2.2.0: a zone of the final score, just below Suspicious
        return verdict == "Safe" and score >= ops["uncertain_score"]
    band = ops["uncertain_band"]
    return band["low"] <= p <= band["high"] and not evidence


def abstain_reasons(q: dict, p: float, R: float, C: float, risky_ident: bool, ops: dict,
                    score: float = 0, verdict: str = "Safe") -> list[str]:
    evidence = R > 0 or C > 0 or risky_ident
    reasons = []
    if (q["n_words"] < MIN_WORDS or q["letters"] < MIN_LETTERS) and not evidence:
        reasons.append("too_short")
    if q["non_latin_ratio"] > MAX_NON_LATIN and not (R >= STRONG_RULES or C > 0 or risky_ident):
        reasons.append("non_latin_script")
    if q["url_ratio"] > MAX_URL_RATIO and not (risky_ident or C > 0):
        reasons.append("mostly_url")
    if in_doubt(p, score, verdict, evidence, ops):
        reasons.append("uncertain_model")
    return reasons


def analyze(text: str, sender: str | None, report_counts: dict[tuple[str, str], int],
            model: ScamModel | None = None, listed_links: dict[str, str] | None = None) -> dict:
    model = model or get_model()
    ops = model.ops
    pred = model.predict(text)
    flags, rule_spans, idents = rules.check(text, sender)
    notes = flags[0].pop("notes", [])
    for f in flags:
        f.pop("notes", None)
    q = quality_signals(text)

    language = indic.language_of(text) if q["non_latin_ratio"] > MAX_NON_LATIN else None
    p = pred.scam_probability
    R = rules_component(flags)
    n_max = 0
    report_spans = []
    for it in idents:
        n = report_counts.get((it["kind"], it["value"]), 0)
        it["reports"] = n
        if n >= MIN_REPORTERS:
            n_max = max(n_max, n)
            report_spans.append({"start": it["start"], "end": it["end"], "text": it["raw"], "source": "report",
                                 "rule": "community_report"})
    C = community_component(n_max)
    fusion = model.card.get("fusion") or {}
    hits = {f["id"]: f["weight"] for f in flags if f["hit"]}
    if language:
        links = {it["analysis"]["risk"] for it in idents if it["kind"] in ("url", "upi_link")}
        risk = next((r for r in ("high", "medium") if r in links), "low")
        score = int(round(100 * indic.combine(set(hits), risk, "asks_action" in hits, C)))
        for f in flags:  # show the points that were really used for this message
            if f["hit"]:
                f["weight"] = indic.points(f["id"], risk)
    elif fusion.get("type") == "learned":
        score = int(round(100 * fuse_learned(p, hits, C, fusion)))
    else:
        score = int(round(100 * fuse(p, R, C)))
    listed_links = listed_links or {}
    for it in idents:
        if it["raw"] in listed_links:
            it["analysis"]["risk"] = "high"
            rule_spans.append({"start": it["start"], "end": it["end"], "text": it["raw"], "source": "rule",
                               "rule": "safe_browsing"})
    if listed_links:
        score = max(score, ops["scam_score"])
    own_place = (not language and not C and score >= ops["suspicious_score"]
                 and only_own_place(text, idents, set(hits)))
    if own_place:  # only the model's word patterns speak against it: uncertain, not "scam"
        score = ops["suspicious_score"] - 1
    verdict = verdict_for(score, ops, set(hits))
    risky_ident = any(it["analysis"]["risk"] in ("high", "medium") for it in idents)
    if language:
        reasons = native_reasons(q, verdict, set(hits), risky_ident)
    else:
        reasons = ["own_place"] if own_place else abstain_reasons(q, p, R, C, risky_ident, ops, score, verdict)
    status = "insufficient_confidence" if reasons else "decided"

    flags.append({"id": "community_report",
                  "label": f"Contains a number, UPI ID or link reported by {MIN_REPORTERS}+ other users",
                  "hit": n_max > 0, "weight": round(C, 3),
                  "details": [f"{it['raw']}: reported by {it['reports']} user{'s' if it['reports'] != 1 else ''} (unverified)"
                              for it in idents if it.get("reports")]})

    if listed_links:  # weight 1: it decides the verdict on its own
        flags.append({"id": "safe_browsing", "label": safebrowsing.label(sorted(listed_links.values())[0]),
                      "hit": True, "weight": 1.0, "details": sorted(listed_links)})

    probs = pred.category_probs
    best_scam = max(SCAM_CATEGORIES, key=lambda c: probs.get(c, 0))
    best_safe = max(SAFE_CATEGORIES, key=lambda c: probs.get(c, 0))
    category = pred.category
    if verdict == "Scam" and category in SAFE_CATEGORIES:
        category = best_scam
    elif verdict == "Safe" and category in SCAM_CATEGORIES:
        category = best_safe

    guess = indic.category(text, set(hits)) if language else None
    if guess:
        category = guess

    band = ops["uncertain_band"]
    model_says_scam = p >= ops["model_threshold"]
    in_band = band["low"] <= p <= band["high"] and "uncertain_score" not in ops
    if reasons or in_band:
        level = "low"
    elif language:
        level = "medium"  # word lists only, no model behind it
    elif model_says_scam == (verdict != "Safe"):
        level = "high"
    else:
        level = "medium"  # rules / reports overrode the model

    if status == "insufficient_confidence":
        advice = (OWN_PLACE_ADVICE if own_place else list(ABSTAIN_ADVICE)) + GENERIC_ADVICE
    else:
        advice = list(ADVICE.get(category, []))
        if verdict != "Safe":
            advice += GENERIC_ADVICE
        elif any(f["hit"] for f in flags):
            advice.append("One or more red flags were found - read the checklist before acting.")

    advice = notes + advice  # B2: short caution tips (collect request, delivery code) come first
    spans = report_spans + rule_spans + (pred.spans if not language and (p >= 0.25 or verdict != "Safe") else [])
    top = sorted(probs.items(), key=lambda kv: -kv[1])[:3]
    return {
        "score": score,
        "verdict": verdict,
        "status": status,
        "abstain_reasons": [{"id": r, "text": REASON_TEXT[r].format(language=language)} for r in reasons],
        "scam_probability": round(p, 4),
        "language": language,  # set when the word lists for an Indian script decided, not the model
        "confidence_level": level,
        "category": category,
        "category_label": CATEGORY_LABELS[category],
        "category_confidence": round(probs.get(category, 0.0), 3),
        "top_categories": [{"category": c, "label": CATEGORY_LABELS[c], "p": round(v, 3)} for c, v in top],
        "components": {"model": 0.0 if language else round(p, 3), "rules": round(R, 3), "community": round(C, 3)},
        "thresholds": {"suspicious": ops["suspicious_score"], "scam": ops["scam_score"],
                       "uncertain_from": ops.get("uncertain_score"),
                       "uncertain_low": band["low"], "uncertain_high": band["high"]},
        "input_quality": q,
        "spans": spans,
        "flags": flags,
        "identifiers": [{k: it[k] for k in ("kind", "value", "raw", "start", "end", "reports")} |
                        {"risk": it["analysis"]["risk"]} for it in idents],
        "advice": advice,
        "model_version": model.version,
    }
