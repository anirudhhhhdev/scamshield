"""Optional Google Safe Browsing lookup for links (B8), v4 threatMatches:find.

Off until SAFE_BROWSING_API_KEY is set. Only the link itself is sent, without its query string,
fragment or any user name, because those can hold personal data; the message is never sent.
If Google is slow or unreachable the check is skipped: our own link rules still apply.
"""
from __future__ import annotations

import ipaddress
import logging
import re
from urllib.parse import urlsplit

from cachetools import TTLCache
from starlette.concurrency import run_in_threadpool

from ..config import get_settings
from .outbound import OutboundError, post_json

log = logging.getLogger("scamshield.safebrowsing")
FIND_URL = "https://safebrowsing.googleapis.com/v4/threatMatches:find"
MAX_LINKS = 10
TIMEOUT_S = 2.0
THREATS = {
    "SOCIAL_ENGINEERING": "phishing",
    "MALWARE": "malware",
    "UNWANTED_SOFTWARE": "unwanted software",
    "POTENTIALLY_HARMFUL_APPLICATION": "a harmful app",
}
_cache: TTLCache = TTLCache(maxsize=5000, ttl=300)  # cleaned link -> threat name or None


def enabled() -> bool:
    return bool(get_settings().safe_browsing_api_key)


def label(threat: str) -> str:
    return f"Google Safe Browsing lists this link as suspected {threat} (advisory provided by Google)"


def clean(raw: str) -> str | None:
    """scheme://host[:port]/path, or None if this is not a public web address."""
    raw = raw.strip()
    try:
        p = urlsplit(raw if re.match(r"^[a-z][a-z0-9+.\-]*://", raw, re.I) else "http://" + raw)
        host, port = (p.hostname or "").rstrip("."), p.port
    except ValueError:
        return None
    if p.scheme.lower() not in ("http", "https") or "." not in host:
        return None
    try:
        if not ipaddress.ip_address(host).is_global:
            return None
    except ValueError:
        pass  # a normal domain name
    return f"{p.scheme.lower()}://{host}{f':{port}' if port else ''}{p.path or '/'}"


def _find(urls: list[str]) -> dict[str, str]:
    data = post_json(FIND_URL, {
        "client": {"clientId": "scamshield", "clientVersion": "1"},
        "threatInfo": {"threatTypes": list(THREATS), "platformTypes": ["ANY_PLATFORM"],
                       "threatEntryTypes": ["URL"], "threatEntries": [{"url": u} for u in urls]},
    }, {"X-Goog-Api-Key": get_settings().safe_browsing_api_key}, timeout=TIMEOUT_S)
    return {m["threat"]["url"]: THREATS.get(m.get("threatType"), "a threat") for m in data.get("matches", [])}


async def check(links: list[str]) -> tuple[dict[str, str], bool]:
    """({link as written: threat} for listed links, True if every checkable link was checked)."""
    cleaned = {raw: c for raw in links if (c := clean(raw))}
    if not enabled() or not cleaned:
        return {}, False
    wanted = list(dict.fromkeys(cleaned.values()))[:MAX_LINKS]
    known = {u: _cache[u] for u in wanted if u in _cache}
    todo = [u for u in wanted if u not in known]
    if todo:
        try:
            found = await run_in_threadpool(_find, todo)
        except (OutboundError, KeyError, TypeError, AttributeError) as e:
            log.warning("Safe Browsing check skipped: %s", e if isinstance(e, OutboundError) else type(e).__name__)
        else:
            for u in todo:
                known[u] = _cache[u] = found.get(u)
    hits = {raw: known[u] for raw, u in cleaned.items() if known.get(u)}
    return hits, all(u in known for u in cleaned.values())


def clear_cache() -> None:
    _cache.clear()
