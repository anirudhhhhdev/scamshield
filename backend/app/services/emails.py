"""E-mail address checks: does the address fit who the message claims to be from?"""
from __future__ import annotations

import re

from .urls import OFFICIAL, analyze_url

# Anyone can open an account here in a minute, so a bank or a company never writes from one.
FREE_PROVIDERS = {"gmail.com", "googlemail.com", "yahoo.com", "yahoo.co.in", "yahoo.in", "outlook.com", "hotmail.com",
                  "live.com", "rediffmail.com", "protonmail.com", "proton.me", "icloud.com", "aol.com", "zohomail.in",
                  "yandex.com", "mail.com", "gmx.com"}
# Words in the name part that claim to be an organisation's staff ("sbi.support@gmail.com")
STAFF_WORDS = {"support", "helpdesk", "help", "care", "customercare", "kyc", "verify", "refund", "refunds", "claim", "claims",
               "lottery", "reward", "rewards", "loan", "loans", "bank", "sbi", "hdfc", "hdfcbank", "icici", "icicibank",
               "axisbank", "kotak", "pnb", "paytm", "phonepe", "rbi", "npci", "amazon", "flipkart", "police", "cbi",
               "customs", "incometax", "hr", "recruitment", "recruiter", "job", "jobs"}


def analyze_email(value: str, claims_brand: str | None = None) -> dict:
    """`claims_brand` is the organisation named in the message text, if there is one."""
    addr = value.strip().lower()
    local, _, domain = addr.rpartition("@")
    flags: list[dict] = []
    if domain in FREE_PROVIDERS:
        if claims_brand:
            flags.append({"id": "free_email_brand", "severity": "high",
                          "label": f"The message is about '{claims_brand}' but uses a free {domain} address"})
        elif STAFF_WORDS & set(re.split(r"[._+\-\d]+", local)):
            flags.append({"id": "free_email_staff", "severity": "medium",
                          "label": f"Looks like an office address, but anyone can create a {domain} address"})
        else:
            flags.append({"id": "free_email", "severity": "info", "label": f"Personal address at {domain}"})
        host = domain
    else:
        a = analyze_url(domain)
        host = a["registrable_domain"]
        flags += [f for f in a["flags"] if f["severity"] != "info"]
        if a["official_brand"]:
            flags.append({"id": "official_domain", "severity": "info",
                          "label": f"{host} is the official domain of {OFFICIAL[host]}. The sender name can still be faked."})
    sev = {f["severity"] for f in flags}
    return {"kind": "email", "value": addr, "domain": host, "flags": flags,
            "risk": "high" if "high" in sev else "medium" if "medium" in sev else "low"}
