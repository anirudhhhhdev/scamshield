"""Hand-written red-flag rules. Each rule returns the character spans that triggered it."""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from . import indic
from .emails import analyze_email
from .identifiers import extract, norm_phone
from .upi import analyze_upi, analyze_upi_link
from .urls import analyze_url

# B4: negation anywhere in the sentence before (or inside) the match, English + Hindi/Hinglish.
# Bare Hinglish "na" is left out on purpose: "bata do na" is a request tag, not a negation.
# (messages in Indian scripts have their own word lists and negation, see indic.py)
NEGATION_RE = re.compile(
    r"\b(do not|don't|dont|do n't|never|not|no one|nobody|mat|nahi|nahin|kabhi nahi|kabhi bhi nahi|"
    r"na (?:bata|bhej|share|de)\w*|kisi ko(?: bhi)? (?:mat|na|nahi))\b", re.I)
# "Don't panic, just share the OTP": a contrast word after the negation ends its scope
CONTRAST_RE = re.compile(r"\b(but|just|only|bas|sirf|however|lekin|par)\b", re.I)
SENTENCE_END = re.compile(r"[.!?\n।]")


def negated(text: str, start: int, end: int) -> bool:
    """True if a negation word sits in the same sentence before the match (or inside it, as in
    "OTP kisi ko mat batayein") and no contrast word comes between it and the match."""
    sent_start = max((m.end() for m in SENTENCE_END.finditer(text, 0, start)), default=0)
    window = text[sent_start:end]
    last = None
    for m in NEGATION_RE.finditer(window):
        last = m
    if last is None:
        return False
    match_offset = start - sent_start
    if last.end() <= match_offset and CONTRAST_RE.search(window, last.end(), match_offset):
        return False
    return True


@dataclass
class Rule:
    id: str
    label: str
    weight: float
    patterns: list[str] = field(default_factory=list)
    negatable: bool = False

    def __post_init__(self):
        self._res = [re.compile(p, re.I) for p in self.patterns]

    def find(self, text: str) -> list[tuple[int, int]]:
        spans = []
        for rx in self._res:
            for m in rx.finditer(text):
                if self.negatable and negated(text, m.start(), m.end()):
                    continue
                spans.append((m.start(), m.end()))
        return spans


TEXT_RULES = [
    Rule("urgency", "Creates urgency or threatens a block / disconnection", 0.12, [
        r"\b(urgent(ly)?|immediate(ly)?|turant|jaldi|right now|asap)\b",
        r"\bwithin \d+ ?(hours?|hrs?|minutes?|mins?)\b",
        r"\b(today|tonight|aaj( raat)?)\b[^.]{0,30}\b(block\w*|suspend\w*|disconnect\w*|band|kaat|cut|clos\w+|deactivat\w+|expire\w*)",
        r"\b(will be|has been|is)\s+(temporarily\s+)?(blocked|suspended|disconnected|deactivated|frozen|closed|locked)\b",
        r"\b(last|final) (chance|warning|reminder|notice)\b",
        r"\bexpires? (today|in \d+)",
    ]),
    Rule("asks_secret", "Asks you to share an OTP, PIN, CVV or password", 0.40, [
        r"\b(share|send|tell|forward|provide|give|reply with|bata\w*|bhej\w*)\b[^.]{0,40}\b(otp|one time password|pin|cvv|password|verification code|\d-digit code|code)\b",
        r"\b(otp|verification code|pin)\b[^.]{0,30}\b(bata\w*|bhej\w*|forward|share kar\w*)\b",
    ], negatable=True),
    Rule("upi_collect", "'Collect request' or 'enter PIN to receive money'", 0.35, [
        r"\b(enter|put|daal\w*|type)\b[^.]{0,20}\b(upi )?pin\b[^.]{0,30}\b(receive|get|claim|credit|milenge|aa jayenge|receive ho)",
        r"\b(accept|approve)\b[^.]{0,25}\b(collect )?request\b[^.]{0,40}\b(receive|get|refund|cashback|claim|credit|prize|reward|paise)",
        r"\bcollect request\b[^.]{0,40}\b(to receive|to get|refund|cashback|claim|prize|reward)\b",
        r"\bpin daal\w*",
        r"\b(upi )?pin\b[^.]{0,20}\b(to (get|receive|claim) (the |your )?(money|payment|amount|refund|cashback)|milenge|aa jayenge)",
        r"\bscan\b[^.]{0,30}\bqr\b[^.]{0,40}\b(receive|refund|get)\b",
    ], negatable=True),
    Rule("impersonation", "Claims to be bank, customer-care or government staff", 0.15, [
        r"\b(calling|call|speaking|bol raha|bol rahi|this is|i am|main)\b[^.]{0,15}\b(from )?(your |the )?(bank|customer care|head office|kyc (officer|department)|rbi|npci|electricity (board|department|officer)|telecom department|trai)\b",
        r"\b(bank|kyc|electricity) (officer|executive|manager)\b",
    ]),
    Rule("app_install", "Asks you to install an app, APK or screen-sharing tool", 0.25, [
        r"\b(anydesk|teamviewer|quick ?support|rustdesk|airdroid)\b",
        r"\.apk\b",
        r"\b(install|download)\b[^.]{0,20}\b(app|application)\b[^.]{0,30}(http|www|\.[a-z]{2,6}/)",
    ]),
    Rule("threat", "Threatens arrest, legal action or leaking private content", 0.25, [
        r"\b(arrest\w*|warrant|fir|cbi|crime branch|cyber (cell|police|crime)|digital arrest|money laundering)\b",
        r"\b(police|inspector|customs|narcotics|ncb|enforcement directorate|trai officer)\b",
        r"\b(drugs|mdma|narcotic\w*|illegal (items|goods)|fake passports?)\b",
        r"\b(case|fir|complaint)\b[^.]{0,20}\b(registered|filed|lodged|booked)\b",
        r"\b(join|stay on|be on|connect on)\b[^.]{0,25}\b(video|skype|whatsapp) call\b",
    ]),
    # pay-or-I-leak threats are never legitimate, so this one is part of the safety floor
    Rule("extortion", "Threatens to leak your photos or videos unless you pay", 0.30, [
        r"\b(video|photos?|pics?)\b[^.]{0,40}\b(viral|leak\w*|upload\w*|contacts|family|relatives)\b",
        r"\b(photos?|videos?) will be (sent|shared|uploaded)",
        r"\b(bhej\w*|de do|pay|transfer)\b[^.]{0,25}\bwarna\b",
        r"\bviral kar (dunga|dungi|denge|di jayegi|diya jayega)\b",
        r"\bsab ?(ko|ke paas|logon ko) bhej (dunga|dungi|denge)\b",
        r"\b(video|photos?|pics?)\b[^.]{0,15}\bmere paas\b",
    ]),
    Rule("money_lure", "Promises prizes, guaranteed returns or easy daily income", 0.15, [
        r"\b(you('ve| have)? won|winner|lucky draw|lottery|jeete|inam)\b",
        r"\b(guaranteed|pakka|100%)\b[^.]{0,20}\b(return|profit|returns)\b",
        r"\b(double (your|karo)|paisa double)\b",
        r"\bearn\b[^.]{0,30}\b(daily|per day|roz|weekly|per task)\b",
        r"\b(work from home|ghar baithe|part[- ]time job)\b",
        r"\b\d+% (daily|return)",
    ]),
    Rule("fee_first", "Asks for a fee before you receive money, a job or a prize", 0.15, [
        r"\b(processing|registration|joining|file|insurance|clearance|delivery|gst|training|withdrawal tax|security deposit|redelivery) (fee|charges?|tax)\b",
    ]),
]

# Signs that only the Indian-script word lists look for (in English the ML model covers these ideas)
INDIC_RULES = {
    "service_block": ("Says there is a problem with an account, card, SIM or connection, or that it will be blocked", 0.50),
    "verify_request": ("Asks you to verify, update or reset an account", 0.40),
    "asks_details": ("Asks for bank, card or ID details", 0.45),
    "asks_action": ("Then asks you to pay, open a link or call", 0.40),
}

FORMAT_RE = [
    re.compile(r"!{2,}"),
    re.compile(r"\b(dear (customer|user|consumer|valued customer|winner))\b", re.I),
    re.compile(r"\b(acount|verfy|immediatly|updte|suspand|recieve|detials|plz|kindly)\b", re.I),
    re.compile(r"(?:[\U0001F300-\U0001FAFF\u2600-\u27BF]\s*){3,}"),  # emoji runs (B3 #13)
]

# B2: contexts where sharing a code is how the service works (delivery partner, driver, ...)
LEGIT_RECIPIENT_RE = re.compile(
    r"\b(with|to)\s+(the\s+|your\s+|our\s+)?(delivery\s+(partner|agent|executive|associate|person)|driver|captain|"
    r"rider|technician|valet|agent at (the|your) door)\b"
    r"|\b(delivery partner|driver|captain|rider|delivery agent)\s+ko\b"
    r"|\bat (the time of )?(delivery|pickup|your doorstep)\b"
    r"|\bto (receive|collect) (your|the) (order|package|parcel|delivery)\b"
    r"|\bto (start|begin|end) (your |the )?(ride|trip)\b"
    r"|\bonly (after|when) (you are in the car|boarding|receiving)", re.I)
SCAM_RECIPIENT_RE = re.compile(
    r"\b(caller|bank (officer|staff|executive|manager)|executive|customer care|helpline|our team|kyc (officer|desk)|"
    r"police|officer|this number|whatsapp|reply|sms)\b|https?://|\bbit\.ly|\.apk\b", re.I)
# B2 #5, #6: wifi passwords and promo / referral codes are not secrets
HARMLESS_SECRET_RE = re.compile(
    r"\b(wi-?fi|hotspot|wifi ka) (password|pass)\b|\b(promo|coupon|referral|discount|gift) code\b"
    r"|\bcode\s+[A-Z]{2,}[A-Z0-9]*\d+[A-Z0-9]*\b|\bto (your |all your )?friends\b", re.I)
COLLECT_MENTION_RE = re.compile(r"\bcollect request\b", re.I)
PRIZE_RE = re.compile(r"\b(you('ve| have)? won|winner|lucky draw|lottery|jeete)\b", re.I)

BRAND_RE = re.compile(r"\b(sbi|hdfc|icici|axis|kotak|pnb|bank|yono|paytm|phonepe|google pay|amazon|flipkart|"
                      r"electricity|bescom|bijli|india post|courier|rbi|npci|police|cbi|kbc|jio|airtel)\b", re.I)
PAY_RE = re.compile(r"\b(pay|send|transfer|deposit|bhej\w*|fee|charges?|approve|accept)\b", re.I)
OFFICIAL_SENDER_RE = re.compile(r"^([A-Z]{2}-)?[A-Z0-9]{6}(-[SPTG])?$")


def check(text: str, sender: str | None = None) -> tuple[list[dict], list[dict], list[dict]]:
    """Return (flags, rule_spans, identifier_analyses)."""
    flags: list[dict] = []
    spans: list[dict] = []

    notes: list[str] = []
    native = indic.signs(text)
    found = native.hits if native else {}
    for rule in TEXT_RULES:
        hits = rule.find(text)
        if native:
            if rule.negatable:
                hits = [h for h in hits if not indic.negated(text, *h)]
            hits = sorted(set(hits + found.get(rule.id, [])))
        if rule.id == "asks_secret" and hits:
            legit = LEGIT_RECIPIENT_RE.search(text) and not SCAM_RECIPIENT_RE.search(text)
            harmless = [h for h in hits if HARMLESS_SECRET_RE.search(text[max(0, h[0] - 10):h[1] + 25])]
            if legit:
                notes.append("Shares a code with a delivery partner or driver, which is how these services work. "
                             "Only give it in person, never to a caller.")
                hits = []
            elif harmless:
                hits = [h for h in hits if h not in harmless]
        flags.append({"id": rule.id, "label": rule.label, "hit": bool(hits), "weight": rule.weight if hits else 0.0})
        spans += [{"start": s, "end": e, "text": text[s:e], "source": "rule", "rule": rule.id} for s, e in hits]
    if COLLECT_MENTION_RE.search(text) and not next(f for f in flags if f["id"] == "upi_collect")["hit"]:
        notes.append("A collect request takes money FROM you. Approve it only if you know the person and expect to pay.")

    for rid, (label, weight) in INDIC_RULES.items():
        hits = found.get(rid, [])
        flags.append({"id": rid, "label": label, "hit": bool(hits), "weight": weight if hits else 0.0})
        spans += [{"start": s, "end": e, "text": text[s:e], "source": "rule", "rule": rid} for s, e in hits]
    # urgency alone is not enough: "hurry, the sale ends today" with a link is ordinary advertising
    scam_idea = native and any(f["hit"] and f["id"] != "urgency" for f in flags)

    # identifiers -> link / UPI rules
    idents = extract(text)
    link_hit, upi_hit, email_hit = [], [], []
    named = BRAND_RE.search(text)
    for it in idents:
        if it["kind"] == "url":
            a = analyze_url(it["raw"])
        elif it["kind"] == "upi":
            a = analyze_upi(it["raw"])
        elif it["kind"] == "upi_link":
            a = analyze_upi_link(it["raw"])
        elif it["kind"] == "email":
            a = analyze_email(it["raw"], named.group() if named else None)
            if a["risk"] in ("high", "medium"):
                email_hit.append(it)
        else:
            a = {"risk": "low", "flags": []}
        it["analysis"] = {"risk": a["risk"], "flags": a["flags"]}
        if it["kind"] in ("url", "upi_link") and a["risk"] in ("high", "medium"):
            link_hit.append(it)
        asks_payment = it["kind"] == "upi" and PAY_RE.search(text)
        if it["kind"] in ("upi", "upi_link") and (a["risk"] in ("high", "medium") or asks_payment):
            upi_hit.append(it)
        if a["risk"] in ("high", "medium") or asks_payment:
            spans.append({"start": it["start"], "end": it["end"], "text": it["raw"], "source": "rule",
                          "rule": {"url": "risky_link", "email": "risky_email"}.get(it["kind"], "personal_upi")})

    urls = [i for i in idents if i["kind"] == "url"]  # opening an official website is fine
    if scam_idea and (native.action or any(i["kind"] in ("url", "phone", "upi", "upi_link") for i in idents)) \
            and not (urls and all(i["analysis"].get("official_brand") for i in urls) and len(urls) == len(idents)):
        next(f for f in flags if f["id"] == "asks_action").update(hit=True, weight=INDIC_RULES["asks_action"][1])
        spans += [{"start": s, "end": e, "text": text[s:e], "source": "rule", "rule": "asks_action"} for s, e in native.action]

    link_w = 0.0
    if link_hit:
        link_w = 0.25 if any(i["analysis"]["risk"] == "high" for i in link_hit) else 0.15
    flags.append({"id": "risky_link", "label": "Shortened, look-alike or unsafe link", "hit": bool(link_hit),
                  "weight": link_w, "details": [f"{i['raw']} — " + "; ".join(f["label"] for f in i["analysis"]["flags"] if f["severity"] != "info")
                              for i in link_hit][:3]})
    upi_w = 0.0
    if upi_hit:
        upi_w = 0.2 if any(i["analysis"]["risk"] == "high" for i in upi_hit) else 0.1
    flags.append({"id": "personal_upi", "label": "Asks for payment to a personal or suspicious UPI ID",
                  "hit": bool(upi_hit), "weight": upi_w,
                  "details": [f"{i['raw']} — " + ("; ".join(f["label"] for f in i["analysis"]["flags"]) or "payment requested to this UPI ID")
                              for i in upi_hit][:3]})

    email_w = 0.0
    if email_hit:
        email_w = 0.25 if any(i["analysis"]["risk"] == "high" for i in email_hit) else 0.15
    flags.append({"id": "risky_email", "label": "E-mail address does not fit who it claims to be", "hit": bool(email_hit),
                  "weight": email_w,
                  "details": [f"{i['raw']} — " + "; ".join(f["label"] for f in i["analysis"]["flags"] if f["severity"] != "info")
                              for i in email_hit][:3]})

    # sender
    sender_hit, sender_detail = False, None
    if sender and sender.strip():
        s = sender.strip()
        is_mobile = norm_phone(s) is not None
        brand = BRAND_RE.search(text)
        if is_mobile and brand:
            sender_hit = True
            sender_detail = f"Claims to be about '{brand.group()}' but comes from a personal mobile number"
        elif not is_mobile and not OFFICIAL_SENDER_RE.match(s.upper()):
            sender_hit = True
            sender_detail = "Sender ID does not match the registered header format (e.g. VM-HDFCBK)"
    flags.append({"id": "non_official_sender", "label": "Sent from a non-official number or ID",
                  "hit": sender_hit, "weight": 0.15 if sender_hit else 0.0,
                  "details": [sender_detail] if sender_detail else [],
                  "checked": bool(sender and sender.strip())})

    # format anomalies
    fmt_hits = [(m.start(), m.end()) for rx in FORMAT_RE for m in rx.finditer(text)]
    letters = [c for c in text if c.isalpha()]
    shouting = len(letters) > 30 and sum(c.isupper() for c in letters) / len(letters) > 0.6
    fmt = len(fmt_hits) >= 2 or shouting
    flags.append({"id": "format_anomaly", "label": "Odd grammar, spelling or formatting", "hit": fmt,
                  "weight": 0.08 if fmt else 0.0})
    if fmt:
        spans += [{"start": s, "end": e, "text": text[s:e], "source": "rule", "rule": "format_anomaly"} for s, e in fmt_hits]
    # B3 #13: a prize claim dressed up with emoji / "!!!" and nothing else ("🎉🎉🎉 You won!!! 🎁")
    hype = bool(PRIZE_RE.search(text)) and fmt
    flags.append({"id": "prize_hype", "label": "Claims you won a prize, with excited formatting", "hit": hype,
                  "weight": 0.1 if hype else 0.0})
    for f in flags:
        f.setdefault("notes", [])
    flags[0]["notes"] = notes  # carried to the analyzer as caution tips
    return flags, spans, idents
