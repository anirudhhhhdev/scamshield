"""Small JSON-over-HTTPS client for the optional outside services (e-mail, Safe Browsing).

Standard library only. Errors never contain the request, because it can hold an API key,
an e-mail address or a reset link.
"""
from __future__ import annotations

import http.client
import json
import urllib.error
import urllib.request


class OutboundError(Exception):
    """The outside service could not be reached or answered with an error."""


def post_json(url: str, payload: dict, headers: dict[str, str], timeout: float) -> dict:
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "Accept": "application/json", **headers})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as res:
            body = res.read(1_000_000)
        data = json.loads(body or b"{}")
    except urllib.error.HTTPError as e:
        raise OutboundError(f"HTTP {e.code}") from None
    except (OSError, http.client.HTTPException, ValueError) as e:
        raise OutboundError(type(e).__name__) from None
    if not isinstance(data, dict):
        raise OutboundError("unexpected response")
    return data
