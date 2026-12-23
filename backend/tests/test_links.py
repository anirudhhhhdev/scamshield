"""B8 / B9: official domains and new UPI handles must not be flagged; phishing examples stay high."""
import pytest

from app.services.upi import analyze_upi
from app.services.urls import analyze_url


@pytest.mark.parametrize("domain", ["sbicard.com", "hdfclife.com", "amazonpay.in", "kotaksecurities.com",
                                    "paytmbank.com", "icicidirect.com", "axismf.com", "www.onlinesbi.sbi",
                                    "retail.onlinesbi.sbi.co.in"])
def test_official_group_domains_are_low(domain):
    r = analyze_url("https://" + domain)
    assert r["risk"] == "low", r["flags"]


@pytest.mark.parametrize("url", ["http://hdfcbamk.com", "https://sbi-kyc-update.xyz/login", "http://sbi-kyc-update.in",
                                 "https://sbi-rewards.web.app", "https://login.sbi.secure-verify.top",
                                 "http://1.2.3.4/a", "https://xn--sbi-k9a.com"])
def test_phishing_stays_high(url):
    assert analyze_url(url)["risk"] == "high"


def test_brand_alone_is_medium():
    r = analyze_url("https://sbi-points.com")
    assert r["risk"] == "medium"
    assert [f["severity"] for f in r["flags"] if f["id"] == "brand_in_domain"] == ["medium"]


def test_public_suffix_list_is_used_offline():
    assert analyze_url("https://a.b.github.io")["registrable_domain"] == "b.github.io"
    assert analyze_url("https://x.gov.in")["registrable_domain"] == "x.gov.in"


@pytest.mark.parametrize("handle", ["axisb", "ikwik", "naviaxis", "okbizaxis", "pingpay", "superyes"])
def test_new_psp_handles_are_known(handle):
    r = analyze_upi(f"ravi.k@{handle}")
    assert r["psp"] and r["risk"] == "low", r["flags"]


def test_unknown_handle_is_info_only():
    r = analyze_upi("ravi.k@somenewbank")
    assert r["risk"] == "low"
    assert [f["severity"] for f in r["flags"]] == ["info"]


def test_lookalike_handle_and_bait_stay_high():
    assert analyze_upi("priya@okaxls")["risk"] == "high"
    assert analyze_upi("sbi-refund@ybl")["risk"] == "high"
