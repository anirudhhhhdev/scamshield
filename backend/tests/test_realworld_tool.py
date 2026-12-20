"""B6: masking and the eval command of the real-message tool (no real data used here)."""
import json

import pytest

from ml import realworld
from ml.realworld import mask_for_dataset


@pytest.mark.parametrize("raw,gone,kept", [
    ("Money received! Rs 15,000.00 from RAHUL SHARMA (9876543210@ybl) credited to A/c XX1234. UPI Ref 412345678901",
     ["RAHUL", "9876543210", "1234", "412345678901"], ["@ybl", "15,000.00"]),
    ("Dear Priya Nair, your OTP is 482913. Call +91 98765 43210 or mail priya.n@gmail.com",
     ["Priya", "482913", "98765", "priya.n@gmail.com"], ["OTP"]),
    ("Tumhara SBI account block ho gaya. Call 09123456789 abhi", ["9123456789"], ["SBI"]),
    ("Dear customer, update KYC at http://sbi-kyc.in", [], ["Dear customer", "http://sbi-kyc.in"]),
])
def test_masking(raw, gone, kept):
    m = mask_for_dataset(raw)
    for g in gone:
        assert g not in m, m
    for k in kept:
        assert k in m, m


def test_add_and_eval_write_no_text(tmp_path, monkeypatch):
    monkeypatch.setattr(realworld, "STORE", tmp_path / "messages.jsonl")
    monkeypatch.setattr(realworld, "RESULTS", tmp_path / "results")
    realworld.add("Your OTP 123456 for login. Do not share.", "legit", "test fixture", "en", yes=True)
    realworld.add("Your KYC expired, account blocked. Update at http://sbi-kyc.xyz", "scam", "test fixture", "en", yes=True)
    rows = realworld.load()
    assert [r["id"] for r in rows] == ["RW0001", "RW0002"] and "123456" not in rows[0]["text"]
    s = realworld.evaluate(rows, "unit")
    assert s["n"] == 2 and s["n_scam"] == 1
    out = next((tmp_path / "results").iterdir())
    blob = (out / "per_message.json").read_text() + (out / "summary.json").read_text()
    assert "KYC" not in blob and json.loads((out / "summary.json").read_text())["scam_flagged_rate"] == 1.0


def test_add_requires_source(tmp_path, monkeypatch):
    monkeypatch.setattr(realworld, "STORE", tmp_path / "m.jsonl")
    with pytest.raises(SystemExit):
        realworld.add("hi", "legit", "  ", None, yes=True)
