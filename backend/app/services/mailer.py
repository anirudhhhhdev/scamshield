"""Password-reset e-mails through Brevo's HTTP API (A10).

Off until BREVO_API_KEY, EMAIL_FROM and SITE_URL are all set. HTTP is used instead of SMTP
because free hosts commonly block the SMTP ports.
"""
from __future__ import annotations

from ..config import get_settings
from .outbound import post_json

BREVO_URL = "https://api.brevo.com/v3/smtp/email"


def enabled() -> bool:
    s = get_settings()
    return bool(s.brevo_api_key and s.email_from and s.site_url)


def send_reset(to: str, token: str) -> None:
    """Raises OutboundError if the provider does not accept the message."""
    s = get_settings()
    # The token is in the #fragment, which browsers never send to a server, so it stays out of logs.
    link = f"{s.site_url.rstrip('/')}/reset-password#token={token}"
    text = (
        "Someone asked to reset the password of your ScamShield account.\n\n"
        f"To choose a new password, open this link within {s.reset_expire_minutes} minutes:\n{link}\n\n"
        "The link works once. If you did not ask for this, ignore this e-mail; your password has not changed.\n"
        "ScamShield never asks for your password, OTP or PIN by e-mail."
    )
    post_json(BREVO_URL, {"sender": {"name": "ScamShield", "email": s.email_from}, "to": [{"email": to}],
                          "subject": "Reset your ScamShield password", "textContent": text},
              {"api-key": s.brevo_api_key}, timeout=10)
