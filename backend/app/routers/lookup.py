from fastapi import APIRouter, Depends, HTTPException, Request

from .. import ratelimit
from ..schemas import LookupIn
from ..security import optional_user
from ..services import identifiers, safebrowsing
from ..services.community import mask_phone, report_label, report_severity, report_summary_or_none
from ..services.emails import analyze_email
from ..services.upi import analyze_upi, analyze_upi_link
from ..services.urls import analyze_url, looks_like_link

router = APIRouter(prefix="/api/lookup", tags=["lookup"])


SEVERITY_RISK = {"high": "high", "medium": "medium"}
NOT_A_LINK = ("This does not look like a link, UPI ID, e-mail address or phone number. Paste only the link, with its "
              "ending such as .com or .in. To check a whole message, use the Check page.")


@router.post("")
async def lookup(body: LookupIn, request: Request, user: dict | None = Depends(optional_user)):
    """Check a single phone number, UPI ID, e-mail address, URL or upi:// link. Works without an account (B1)."""
    limits = [(ratelimit.LOOKUP_PER_IP, ratelimit.client_ip(request))]
    if user:
        limits.append((ratelimit.LOOKUP_PER_USER, str(user["_id"])))
    ratelimit.enforce(*limits)
    value = body.value.strip()
    kind = body.kind or identifiers.detect_kind(value)
    if kind == "phone":
        norm = identifiers.norm_phone(value)
        if not norm:
            raise HTTPException(422, "Not a valid Indian mobile number")
        result = {"kind": "phone", "value": norm, "risk": "low", "flags": [
            {"id": "mobile", "severity": "info",
             "label": "Personal mobile number - banks and companies send SMS from registered headers like VM-HDFCBK"}]}
    elif kind == "upi":
        result = analyze_upi(value)
    elif kind == "upi_link":
        result = analyze_upi_link(value)
    elif kind == "email":
        if identifiers.detect_kind(value) != "email":
            raise HTTPException(422, "Not a valid e-mail address")
        result = analyze_email(value)
    elif not looks_like_link(value):
        raise HTTPException(422, NOT_A_LINK)
    else:
        result = analyze_url(value)
        listed, checked = await safebrowsing.check([value])
        if value in listed:
            result["risk"] = "high"
            result["flags"].insert(0, {"id": "safe_browsing", "severity": "high",
                                       "label": safebrowsing.label(listed[value])})
        if safebrowsing.enabled():
            result["safe_browsing"] = "listed" if value in listed else "not_listed" if checked else "not_checked"

    # community reports for the identifier itself (and for the payee of a upi:// link)
    report_kind, report_value = kind, result.get("value")
    if kind == "url":
        report_value = identifiers.norm_url(value)
    elif kind == "upi_link":
        report_kind, report_value = "upi", (result.get("params") or {}).get("payee", "").lower()
    demo = bool(user and user.get("is_demo"))
    reports = (await report_summary_or_none(report_kind, report_value, demo) if report_value
               else {"count": 0, "categories": []})
    result["reports"] = reports
    # reports cover phone numbers, UPI IDs and links; an e-mail address has nothing to link to
    result["report_target"] = None if kind == "email" else {"kind": report_kind, "value": report_value}
    sev = report_severity(reports["count"])
    if reports["count"]:
        # B10: unverified community reports; 1-2 reports are information only
        result["flags"].insert(0, {"id": "community_report", "severity": sev, "label": report_label(reports["count"])})
        order = ["low", "medium", "high"]
        if sev in SEVERITY_RISK and order.index(SEVERITY_RISK[sev]) > order.index(result["risk"]):
            result["risk"] = SEVERITY_RISK[sev]
    if kind == "phone":
        result["display_value"] = mask_phone(result["value"])
    return result
