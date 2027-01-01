"""URL risk analysis (rules): shorteners, raw IPs, punycode, lookalike domains, risky TLDs."""
from __future__ import annotations

import ipaddress
import re
from urllib.parse import urlsplit

import tldextract

from .textutil import edit_distance

SHORTENERS = {"bit.ly", "tinyurl.com", "cutt.ly", "is.gd", "rb.gy", "shorturl.at", "t.ly", "goo.gl", "ow.ly",
              "tiny.cc", "rebrand.ly", "bitly.com", "s.id", "v.gd", "shorte.st", "t.co", "lnkd.in", "surl.li"}
SUSPICIOUS_TLDS = {"xyz", "top", "click", "live", "info", "buzz", "icu", "shop", "online", "site", "vip", "cc",
                   "tk", "ml", "ga", "cf", "gq", "rest", "monster", "cyou", "sbs", "cfd", "quest", "support", "work"}
# Free hosting / app platforms: anyone can get a subdomain here in a minute.
FREE_HOSTS = {"github.io", "web.app", "firebaseapp.com", "vercel.app", "netlify.app", "pages.dev", "workers.dev",
              "herokuapp.com", "onrender.com", "glitch.me", "repl.co", "weebly.com", "wixsite.com", "blogspot.com",
              "000webhostapp.com", "ngrok.io", "ngrok-free.app", "trycloudflare.com", "azurewebsites.net"}

# Registrable domain -> brand. A domain is listed only if it is the organisation's own site.
# Source for each group is given in the comment. These pages could NOT be opened from the build
# sandbox (no internet access to them on 2026-12-20), so the list comes from the organisations'
# well-known public sites and should be re-checked against the cited page before relying on it.
OFFICIAL = {
    # Banks - source: each bank's own website; RBI list of banks https://www.rbi.org.in/commonman/English/scripts/banksinindia.aspx
    "onlinesbi.sbi": "SBI", "sbi.co.in": "SBI", "bank.sbi": "SBI",
    "hdfcbank.com": "HDFC Bank", "icicibank.com": "ICICI Bank", "axisbank.com": "Axis Bank",
    "kotak.com": "Kotak", "kotakbank.com": "Kotak", "pnbindia.in": "PNB", "bankofbaroda.in": "Bank of Baroda",
    "bankofbaroda.com": "Bank of Baroda", "canarabank.com": "Canara Bank", "unionbankofindia.co.in": "Union Bank",
    "idfcfirstbank.com": "IDFC First Bank", "indusind.com": "IndusInd Bank", "yesbank.in": "Yes Bank",
    "federalbank.co.in": "Federal Bank", "bankofindia.co.in": "Bank of India", "aubank.in": "AU Small Finance Bank",
    "rblbank.com": "RBL Bank", "idbibank.in": "IDBI Bank",
    # Bank group companies - source: "Subsidiaries / Group companies" pages of the parent bank
    # (sbi.co.in, hdfcbank.com, icicibank.com, axisbank.com, kotak.com)
    "sbicard.com": "SBI Card", "sbimf.com": "SBI Mutual Fund", "sbilife.co.in": "SBI Life", "sbigeneral.in": "SBI General",
    "hdfclife.com": "HDFC Life", "hdfcergo.com": "HDFC ERGO", "hdfcfund.com": "HDFC Mutual Fund", "hdfcsec.com": "HDFC Securities",
    "icicidirect.com": "ICICI Securities", "iciciprulife.com": "ICICI Prudential Life", "icicilombard.com": "ICICI Lombard",
    "icicipruamc.com": "ICICI Prudential AMC", "axismf.com": "Axis Mutual Fund", "axisdirect.in": "Axis Securities",
    "maxlifeinsurance.com": "Axis Max Life", "kotaksecurities.com": "Kotak Securities", "kotakmf.com": "Kotak Mutual Fund",
    "kotaklife.com": "Kotak Life",
    # Payments / wallets - source: the company's own site; UPI apps list https://www.npci.org.in/what-we-do/upi/3rd-party-apps
    "paytm.com": "Paytm", "paytmbank.com": "Paytm Payments Bank", "paytmmoney.com": "Paytm Money", "phonepe.com": "PhonePe",
    "amazonpay.in": "Amazon Pay", "mobikwik.com": "MobiKwik", "cred.club": "CRED", "bhimupi.org.in": "BHIM",
    # Shopping / delivery - source: the company's own site
    "amazon.in": "Amazon", "amazon.com": "Amazon", "flipkart.com": "Flipkart", "myntra.com": "Myntra", "nykaa.com": "Nykaa",
    "swiggy.com": "Swiggy", "zomato.com": "Zomato", "meesho.com": "Meesho", "ajio.com": "AJIO", "bigbasket.com": "bigbasket",
    "delhivery.com": "Delhivery", "bluedart.com": "Blue Dart", "dtdc.in": "DTDC", "dtdc.com": "DTDC",
    # Government / regulators - source: https://www.india.gov.in (National Portal of India) directory
    "india.gov.in": "Govt of India", "indiapost.gov.in": "India Post", "npci.org.in": "NPCI", "rbi.org.in": "RBI",
    "uidai.gov.in": "UIDAI", "incometax.gov.in": "Income Tax", "cybercrime.gov.in": "National Cyber Crime Portal",
    "sancharsaathi.gov.in": "Sanchar Saathi", "epfindia.gov.in": "EPFO", "parivahan.gov.in": "Parivahan",
    "karnataka.gov.in": "Govt of Karnataka", "irctc.co.in": "IRCTC", "bescom.co.in": "BESCOM",
    # Telecom / others - source: the company's own site
    "jio.com": "Jio", "airtel.in": "Airtel", "myvi.in": "Vi", "google.com": "Google", "marutisuzuki.com": "Maruti Suzuki",
}
_EXTRACT = tldextract.TLDExtract(suffix_list_urls=(), cache_dir=None, include_psl_private_domains=True)  # bundled snapshot, no network
BRAND_TOKENS = {"sbi", "onlinesbi", "yono", "hdfc", "hdfcbank", "icici", "icicibank", "axis", "axisbank", "kotak",
                "paytm", "phonepe", "amazon", "flipkart", "indiapost", "npci", "rbi", "uidai", "aadhaar", "incometax",
                "irctc", "bescom", "delhivery", "bluedart", "netbanking", "myntra"}
BAIT_TOKENS = {"kyc", "verify", "update", "secure", "login", "refund", "reward", "claim", "support", "helpdesk",
               "bonus", "gift", "free", "account", "block", "unlock", "pan", "aadhar"}


def _registrable(host: str) -> tuple[str, str]:
    """(registrable domain, public suffix) using the Public Suffix List snapshot bundled with tldextract."""
    r = _EXTRACT(host)
    reg = r.top_domain_under_public_suffix or host
    return reg, r.suffix or host.rsplit(".", 1)[-1]


def has_real_tld(host: str) -> bool:
    return bool(_EXTRACT(host.lower()).suffix)


def looks_like_link(value: str) -> bool:
    """False for ordinary words, so the link checker never answers "No issues found" about them."""
    v = value.strip()
    scheme = re.match(r"^https?://", v, re.I)
    if re.search(r"\s", v) or ("://" in v and not scheme):
        return False
    try:
        host = (urlsplit(v if scheme else "http://" + v).hostname or "").rstrip(".")
    except ValueError:
        return bool(scheme)  # a broken http address: analyze_url reports it as high risk
    if has_real_tld(host):
        return True
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return bool(scheme) and host.isdecimal()  # http://3232238085 is an IP address written as one number


def analyze_url(value: str) -> dict:
    raw = value.strip()
    url = raw if re.match(r"^[a-z][a-z0-9+.\-]*://", raw, re.I) else "http://" + raw
    flags: list[dict] = []
    try:
        parts = urlsplit(url)
        host = (parts.hostname or "").lower().rstrip(".")
    except ValueError:
        host = ""
    if not host:
        return {"kind": "url", "value": raw, "host": None, "risk": "high",
                "flags": [{"id": "bad_url", "label": "Could not parse this as a web address", "severity": "high"}]}

    scheme_given = re.match(r"^https?://", raw, re.I)
    if scheme_given and parts.scheme.lower() == "http":
        flags.append({"id": "no_https", "severity": "medium", "label": "Uses plain http:// - no encryption"})
    if "@" in (parts.netloc or ""):
        flags.append({"id": "userinfo", "severity": "high", "label": "Contains '@' before the host - the real site is after it"})
    try:
        ipaddress.ip_address(host)
        flags.append({"id": "ip_host", "severity": "high", "label": "Points to a raw IP address instead of a domain"})
        is_ip = True
    except ValueError:
        is_ip = False

    reg, tld = _registrable(host) if not is_ip else (host, "")
    brand = OFFICIAL.get(reg)
    if host in SHORTENERS or reg in SHORTENERS:
        flags.append({"id": "shortener", "severity": "medium", "label": f"Link shortener ({reg}) hides the real destination"})
    if "xn--" in host:
        flags.append({"id": "punycode", "severity": "high", "label": "Punycode domain - may use look-alike Unicode letters"})
    last = tld.rsplit(".", 1)[-1]
    if not is_ip and (last in SUSPICIOUS_TLDS or tld == "in.net"):
        flags.append({"id": "suspicious_tld", "severity": "medium",
                      "label": f"'.{tld if tld == 'in.net' else last}' domains are cheap and common in phishing"})
    if not is_ip and tld in FREE_HOSTS:
        flags.append({"id": "free_hosting", "severity": "medium",
                      "label": f"Hosted on {tld} - anyone can create a site there for free"})
    if not is_ip and not brand:
        label = reg.split(".")[0]
        tokens = set(re.split(r"[\-.]", host))
        lookalike = next((o for o in OFFICIAL if edit_distance(label, o.split(".")[0]) in (1, 2)
                          and len(label) >= 4), None)
        brand_hit = sorted(t for t in BRAND_TOKENS if any(
            tok.startswith(t) or tok.endswith(t) or (len(t) >= 5 and t in tok) for tok in tokens))
        if lookalike:
            flags.append({"id": "lookalike", "severity": "high",
                          "label": f"'{reg}' is one or two letters away from the official '{lookalike}'"})
        bait = tokens & BAIT_TOKENS
        if brand_hit and not lookalike:
            # A brand name alone is only medium: many genuine group companies and partners use it.
            # Brand + another warning sign (bait word, cheap TLD, free hosting, raw http) is high.
            others = bait or any(f["id"] in ("suspicious_tld", "free_hosting", "no_https") for f in flags)
            flags.append({"id": "brand_in_domain", "severity": "high" if others else "medium",
                          "label": f"Uses the name '{brand_hit[0]}' but '{reg}' is not on our list of official domains"})
        if bait:
            flags.append({"id": "bait_words", "severity": "medium",
                          "label": f"Domain contains '{sorted(bait)[0]}' - typical of phishing pages"})
    if host.count(".") >= 4:
        flags.append({"id": "deep_subdomain", "severity": "medium", "label": "Unusually many subdomains"})
    if len(raw) > 120:
        flags.append({"id": "long_url", "severity": "low", "label": "Very long URL"})
    if re.search(r"\.apk(\?|$)", parts.path or "", re.I):
        flags.append({"id": "apk", "severity": "high", "label": "Downloads an Android app (.apk) outside the Play Store"})

    sev = {f["severity"] for f in flags}
    risk = "high" if "high" in sev else "medium" if "medium" in sev else "low"
    return {"kind": "url", "value": raw, "host": host, "registrable_domain": reg, "official_brand": brand,
            "risk": risk if not (brand and risk != "high") else "low", "flags": flags}
