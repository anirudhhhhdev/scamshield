"""Messages in Indian scripts. The examples are hand-written (synthetic) and not checked by native speakers."""
import pytest

from app.services import indic, rules
from app.services.analyzer import analyze
from app.services.classifier import get_model


def check(text):
    return analyze(text, None, {}, get_model())


def hits(text):
    return {f["id"] for f in rules.check(text)[0] if f["hit"]}


SCAMS = [
    ("Hindi or Marathi", "आपका SBI खाता आज बंद हो जाएगा, तुरंत KYC अपडेट करें http://sbi-kyc.xyz"),
    ("Hindi or Marathi", "तुमचे बँक खाते आज बंद होईल. ओटीपी लगेच सांगा"),
    ("Bengali", "আপনার বিকাশ একাউন্ট বন্ধ হয়ে যাবে, পিন নম্বর দিন"),
    ("Telugu", "మీరు రూ.25 లక్షల లాటరీ గెలుచుకున్నారు! ప్రాసెసింగ్ ఫీజు రూ.5000 చెల్లించండి 9876543210"),
    ("Tamil", "நீங்கள் டிஜிட்டல் கைது செய்யப்பட்டுள்ளீர்கள். வீடியோ அழைப்பில் இருங்கள், பணம் அனுப்பவும்"),
    ("Kannada", "ನಿಮ್ಮ ಬ್ಯಾಂಕ್ ಖಾತೆ ಇಂದು ಬಂದ್ ಆಗುತ್ತದೆ. ತಕ್ಷಣ ಒಟಿಪಿ ಹಂಚಿಕೊಳ್ಳಿ"),
    ("Malayalam", "നിങ്ങൾക്ക് ലോട്ടറി അടിച്ചു! സമ്മാനം ലഭിക്കാൻ പ്രോസസ്സിംഗ് ഫീസ് അടയ്ക്കുക 9876543210"),
    ("Gujarati", "તમારું બેંક ખાતું બંધ થઈ જશે. તરત ઓટીપી મોકલો"),
    ("Punjabi", "ਤੁਹਾਡਾ ਬੈਂਕ ਖਾਤਾ ਬੰਦ ਹੋ ਜਾਵੇਗਾ। ਤੁਰੰਤ ਓਟੀਪੀ ਭੇਜੋ"),
    ("Odia", "ଆପଣଙ୍କ ବ୍ୟାଙ୍କ ଖାତା ବନ୍ଦ ହୋଇଯିବ। ତୁରନ୍ତ ଓଟିପି ପଠାନ୍ତୁ"),
    ("Urdu", "آپ کا بینک اکاؤنٹ بند ہو جائے گا۔ فوراً او ٹی پی بھیجیں"),
]


@pytest.mark.parametrize("language,text", SCAMS)
def test_scams_are_flagged_in_every_script(language, text):
    r = check(text)
    assert r["language"] == language
    assert r["status"] == "decided" and r["verdict"] in ("Suspicious", "Scam")
    assert r["confidence_level"] == "medium"  # word lists only, never "high"
    assert r["components"]["model"] == 0  # the model never learned these languages and is not used


@pytest.mark.parametrize("text", [
    "HDFC Bank: 482910 आपका OTP है। कोई भी OTP शेयर न करें।",
    "আপনার ওটিপি 482910। এই পিন কারো সাথে শেয়ার করবেন না।",
    "మీ ఓటీపీ 482910. దీన్ని ఎవరితోనూ పంచుకోవద్దు.",
    "உங்கள் ஓடிபி 482910. இதை யாருடனும் பகிர வேண்டாம்.",
    "ನಿಮ್ಮ ಒಟಿಪಿ 482910. ಇದನ್ನು ಯಾರೊಂದಿಗೂ ಹಂಚಿಕೊಳ್ಳಬೇಡಿ.",
    "നിങ്ങളുടെ ഒടിപി 482910. ഇത് ആരുമായും പങ്കുവെക്കരുത്.",
    "તમારો ઓટીપી 482910 છે. કોઈની સાથે શેર ન કરો.",
])
def test_never_share_your_otp_is_not_a_scam_sign(text):
    assert "asks_secret" not in hits(text)
    assert check(text)["status"] == "insufficient_confidence"


@pytest.mark.parametrize("text", [
    "मैंने आपको 500 रुपये भेज दिए हैं, चेक कर लेना",
    "నేను సాయంత్రం ఇంటికి వస్తున్నాను, అన్నం ఉంచు అమ్మా",
    "நாளை காலை பத்து மணிக்கு கூட்டம் இருக்கிறது, மறக்காதே",
])
def test_never_called_safe(text):
    """The checks for these languages are basic, so "no sign found" is not "safe"."""
    r = check(text)
    assert r["status"] == "insufficient_confidence"
    reason = r["abstain_reasons"][0]
    assert reason["id"] == "native_none" and r["language"] in reason["text"]


def test_flag_list_is_the_same_for_every_message():
    """The learned combiner reads the flags by position, so the list must not depend on the message."""
    ids = [[f["id"] for f in rules.check(t)[0]] for t in ("hello there", SCAMS[0][1], SCAMS[3][1])]
    assert ids[0] == ids[1] == ids[2]


def test_english_message_is_untouched():
    r = check("Your SBI account will be blocked today. Update KYC at http://sbi-kyc.xyz")
    assert r["language"] is None and r["components"]["model"] > 0
    assert not {f["id"] for f in r["flags"] if f["hit"]} & set(rules.INDIC_RULES)


def test_highlighted_words_match_the_original_text():
    text = SCAMS[0][1]
    spans = [s for s in check(text)["spans"] if s["source"] == "rule"]
    assert spans and all(text[s["start"]:s["end"]] == s["text"] for s in spans)


def test_word_lists_do_not_mix_scripts():
    """A word with letters of two scripts is a typing mistake and could never match."""
    import unicodedata
    for name in dir(indic):
        rx = getattr(indic, name)
        if hasattr(rx, "pattern") and name not in ("SENTENCE", "DAILY_MONEY", "AMOUNT"):
            for word in rx.pattern.split("|"):
                scripts = {unicodedata.name(c, "?").split()[0] for c in word if ord(c) > 0x5FF and c.isalpha()} - {"ZERO"}
                assert len(scripts) <= 1, (name, word)


def test_long_message_is_fast():
    import time
    t0 = time.perf_counter()
    indic.signs(("आपका खाता बंद हो जाएगा, तुरंत ओटीपी भेजें। " * 60)[:2000])
    assert time.perf_counter() - t0 < 1


def test_points_shown_add_up_to_the_score():
    r = check(SCAMS[3][1])
    rest = 1.0
    for f in r["flags"]:
        rest *= 1 - (f["weight"] if f["hit"] else 0)
    assert round(100 * (1 - rest)) == r["score"]


def test_very_long_messages_are_quick():
    """2,000 digits once took 6 seconds, which would let one visitor slow the server down for everybody."""
    import time
    for text in ("1" * 1999 + "అ", "1," * 900 + "అ" * 200, "రోజు 1" * 330, "रु " * 660, "లక్షల " * 330, "ਵੇਰਵੇ" * 400):
        start = time.perf_counter()
        check(text[:2000])
        assert time.perf_counter() - start < 1
