"""Data loaders, row weights, cut-offs and the "uncertain" zone. Nothing here downloads data."""
import numpy as np
import pytest

from app.services.analyzer import abstain_reasons, in_doubt
from ml.data.reported import clean, letters_key, rows_from
from ml.data.ushaar import parse
from ml.evaluate import false_alarm_threshold, missed_scam_threshold
from ml.experiment import row_weights
from ml.models import make_model
from ml.system_eval import score


def _raw(split, text, label="scam", origin="real", channel="sms"):
    return split, {"text": text, "label": label, "origin": origin, "channel": channel}


def test_reported_loader_removes_masking_tags():
    # the tags appear mostly in scams, so keeping them would give the answer away
    out = clean("Pay now at <URL> or call <PHONE_NUMBER> .")
    assert out == "Pay now at or call."


def test_reported_loader_filters_and_never_shares_a_message_between_splits():
    same = "Your parcel is held, pay the customs fee"
    rows = rows_from([_raw("train", same + " 123"), _raw("test", same + " 987"), _raw("train", "See you at dinner tonight", "safe"),
                      _raw("train", "An advert for shoes, buy now", "spam"), _raw("train", "A made-up scam message", origin="synthetic"),
                      _raw("train", "An e-mail message body", channel="email"), _raw("val", "Already in another dataset")],
                     "sms", "reported_sms", exclude={letters_key("Already in another dataset")})
    assert sorted((r["split"], r["label_binary"]) for r in rows) == [("test", 1), ("train", 0)]


def test_ushaar_parse_keeps_only_clear_latin_rows():
    msg = "<sender>x</sender>\n<msg>{}</msg>\n<link>domain=x</link>"
    assert parse({"prompt": msg.format("Call [PHONE] to claim your prize now"), "verdict": "scam"}) == ("Call to claim your prize now", 1)
    assert parse({"prompt": msg.format("Call me tomorrow please"), "verdict": "suspicious"}) is None
    assert parse({"prompt": msg.format("आपका पार्सल कल आएगा कृपया घर पर रहें"), "verdict": "safe"}) is None


def test_row_weights_balance_scam_and_normal_inside_each_dataset():
    rows = [{"source": "a", "label_binary": 1}] * 9 + [{"source": "a", "label_binary": 0}] + \
           [{"source": "b", "label_binary": 1}] * 2 + [{"source": "b", "label_binary": 0}] * 2
    w = row_weights(rows)
    assert w[:9].sum() == pytest.approx(w[9]) and w[10:12].sum() == pytest.approx(w[12:].sum())
    assert w.mean() == pytest.approx(1.0)


def test_cut_offs_respect_their_targets():
    y = np.array([0] * 100 + [1] * 100)
    s = np.concatenate([np.linspace(0, 0.6, 100), np.linspace(0.4, 1, 100)])
    t = false_alarm_threshold(y, s, 0.05)
    assert (s[y == 0] >= t).mean() <= 0.05 < (s[y == 0] >= t - 0.02).mean()
    u = missed_scam_threshold(y, s, 0.05)
    assert (s[y == 1] < u).mean() <= 0.05


OPS = {"suspicious_score": 54, "scam_score": 87, "uncertain_score": 35, "uncertain_band": {"low": 0.4, "high": 0.6}}
QUALITY = {"n_words": 12, "letters": 60, "non_latin_ratio": 0.0, "url_ratio": 0.0}


def test_uncertain_zone_is_just_below_suspicious():
    assert not in_doubt(0.5, 34, "Safe", False, OPS)
    assert in_doubt(0.1, 35, "Safe", True, OPS) and in_doubt(0.1, 53, "Safe", True, OPS)
    assert not in_doubt(0.5, 54, "Suspicious", False, OPS)
    assert abstain_reasons(QUALITY, 0.1, 0.0, 0.0, False, OPS, 40, "Safe") == ["uncertain_model"]


def test_older_model_cards_keep_their_probability_band():
    old = {k: v for k, v in OPS.items() if k != "uncertain_score"}
    assert in_doubt(0.5, 10, "Safe", False, old) and not in_doubt(0.5, 10, "Safe", True, old)


@pytest.mark.parametrize("name", ["random_forest", "grad_boost"])
def test_comparison_models_train_and_give_probabilities(name):
    rng = np.random.default_rng(0)
    from scipy.sparse import csr_matrix
    X = csr_matrix(rng.random((300, 200)))
    y = (X.toarray()[:, 0] > 0.5).astype(int)
    p = make_model(name, params={"class_weight": None}).fit(X, y).predict_proba(X)[:, 1]
    assert p.shape == (300,) and 0 <= p.min() <= p.max() <= 1


def test_system_score_counts_every_message_once():
    from app.services.classifier import get_model
    rows = [{"text": "Your KYC expired, share your OTP now or your account is blocked", "label_binary": 1},
            {"text": "ok", "label_binary": 0}, {"text": "Are we meeting for lunch tomorrow at the office?", "label_binary": 0}]
    out = score(rows, get_model())
    assert out["scam"]["n"] == 1 and out["scam"]["flagged"] == 1
    n = out["normal"]
    assert n["n"] == 2 == n["flagged"] + n["cant_tell"] + n["called_safe"] and n["cant_tell"] >= 1
