"""Genuine messages that only send you to your own branch or app are "uncertain", not "scam"."""
import time

import pytest

from app.services.analyzer import analyze
from app.services.classifier import get_model, load_model
from app.services.own_place import only_own_place

KYC = "Dear Customer, your SBI KYC is due for periodic update. Please visit your home branch with Aadhaar and PAN."


@pytest.fixture(scope="module")
def model():
    load_model()
    return get_model()


@pytest.mark.parametrize("text", [KYC, "Jio: Your plan expires today. Recharge now with Rs 299 to continue services. MyJio app"])
def test_own_branch_or_app_is_uncertain(model, text):
    a = analyze(text, None, {}, model)
    assert a["status"] == "insufficient_confidence" and [r["id"] for r in a["abstain_reasons"]] == ["own_place"]
    assert a["score"] < a["thresholds"]["suspicious"]


@pytest.mark.parametrize("extra", [" Or update at http://sbi-kyc.xyz", " Or call 9876543210.", " Or reply with your Aadhaar number.",
                                   " Or click the link.", " Share the OTP with our officer.", " Or send a WhatsApp message."])
def test_any_way_in_for_a_stranger_is_still_flagged(model, extra):
    a = analyze(KYC + extra, None, {}, model)
    assert a["status"] == "decided" and a["verdict"] in ("Scam", "Suspicious"), (a["verdict"], a["score"])


def test_reported_number_and_bad_sender_are_not_excused(model):
    assert not only_own_place(KYC, [{"kind": "phone"}], set())
    assert not only_own_place(KYC, [], {"non_official_sender"})
    assert analyze(KYC, "9876543210", {}, model)["verdict"] != "Safe"


def test_long_text_is_fast():
    start = time.perf_counter()
    for text in ("in " * 660, "visit " + "a " * 990, "in " + "a" * 1990, "at the bank " * 160):
        only_own_place(text, [], set())
    assert time.perf_counter() - start < 0.2
