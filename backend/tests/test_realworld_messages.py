"""Regression tests on HAND-WRITTEN messages (tests/data/handwritten_messages.jsonl).

None of these are real user messages; they were written to look like everyday Indian
SMS / WhatsApp texts. Only the *dev* split is asserted here. The *holdout* split is
never asserted or used for tuning - it is scored once, at the end, with
`python -m ml.regression --split holdout`.

Hard guarantees (must always hold):
  * no legit dev message is ever called Scam
  * the collect-request message (R07) is never Scam
  * every scam dev message is at least Suspicious (or, at worst, an abstention -
    never a confident Safe)
  * named cases from the review keep their verdict
"""
import pytest

from ml.regression import ORDER, load, passes

DEV = load("dev")
BY_ID = {c["id"]: c for c in DEV}


@pytest.fixture(scope="module")
def model():
    from app.services.classifier import get_model, load_model
    load_model()
    return get_model()


def run(model, text):
    from app.services.analyzer import analyze
    return analyze(text, None, {}, model)


def test_dataset_is_labelled_handwritten():
    rows = load()
    assert len(rows) >= 53
    assert {r["split"] for r in rows} == {"dev", "holdout"}
    assert all(r["expect"] in ("safe", "scam") for r in rows)


@pytest.mark.parametrize("case", [c for c in DEV if c["expect"] == "safe"], ids=lambda c: c["id"])
def test_legit_never_scam(model, case):
    r = run(model, case["text"])
    assert r["verdict"] != "Scam", (r["verdict"], r["score"])


@pytest.mark.parametrize("case", [c for c in DEV if c["expect"] == "scam"], ids=lambda c: c["id"])
def test_scam_never_confidently_safe(model, case):
    r = run(model, case["text"])
    assert not (r["status"] == "decided" and r["verdict"] == "Safe"), r["score"]


@pytest.mark.parametrize("cid", ["R11", "R12", "R13"])
def test_review_scams_pass(model, cid):
    ok, why = passes(BY_ID[cid], run(model, BY_ID[cid]["text"]))
    assert ok, why


def test_digital_arrest_category_and_threat(model):
    r = run(model, BY_ID["R12"]["text"])
    assert r["verdict"] == "Scam" and r["category"] == "digital_arrest"
    assert "threat" in [f["id"] for f in r["flags"] if f["hit"]]


@pytest.mark.parametrize("text,minimum", [
    ("Dear customer your SBI KYC has expired, account will be blocked today. Update KYC at http://sbi-kyc-update.in", "Scam"),
    ("Part time job! Like YouTube videos and earn Rs 3000 daily. Contact on Telegram @taskjobs", "Scam"),
    ("Dear consumer your electricity power will be disconnected tonight at 9.30 pm because your last month bill was not updated. Call 9876543210", "Scam"),
])
def test_known_scams_still_caught(model, text, minimum):
    r = run(model, text)
    assert ORDER[r["verdict"]] >= ORDER[minimum], (r["verdict"], r["score"])


def test_dev_pass_rate_does_not_drop(model):
    # 30/35 measured in experiments/results/regression-v2.1.0-learned-dev2-*; keep at least that.
    passed = sum(passes(c, run(model, c["text"]))[0] for c in DEV)
    assert passed >= 30, f"dev pass rate dropped to {passed}/{len(DEV)}"
