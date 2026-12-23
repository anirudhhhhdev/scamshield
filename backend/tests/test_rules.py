"""Rule-level fixes from the Dec-2026 review (B2, B3, B4, B14). Model-independent."""
import pytest

from app.services import rules


def hits(text):
    flags, _, _ = rules.check(text)
    return {f["id"] for f in flags if f["hit"]}


@pytest.mark.parametrize("text", [
    "Your Uber ride PIN is 4821. Tell this PIN to your driver to start the trip.",
    "Share OTP 3381 with your delivery partner to receive your Swiggy order",
    "Your Amazon order will be delivered today. Share the delivery code 4821 with the delivery agent only after receiving the package.",
    "bro send me the wifi password pls, guests are here",
    "Flat 20% off on Swiggy! Send this code SWIGGY20 to your friends and both get Rs 100.",
    "Dear Customer, OTP for your SBI transaction is 845721. Please don't ever, under any circumstances, share this OTP with anyone including bank staff.",
    "Aapka OTP 4587 hai. OTP kisi ko mat batayein. Bank kabhi OTP nahi maangta. -SBI",
    "Your Zepto order is arriving. Share OTP 8812 with our delivery partner.",
    "Delivery partner ko OTP 4410 batayein.",
])
def test_legitimate_code_sharing_is_not_an_ask(text):
    assert "asks_secret" not in hits(text)


@pytest.mark.parametrize("text", [
    "Hello, I am calling from Swiggy customer care. To process your refund please share the OTP you just received.",
    "Sir please send the OTP, I am the delivery boy standing at your gate",
    "Don't panic sir, just share the OTP and your account will be safe",
    "Bank officer here, OTP bata do na jaldi",
    "Share the OTP with our executive to complete KYC",
    "आपका खाता बंद हो जाएगा, ओटीपी तुरंत बताएं",
])
def test_real_asks_still_fire(text):
    assert "asks_secret" in hits(text)


def test_negation_scope_is_the_sentence():
    assert rules.negated("Never, ever share your OTP with anyone.", 13, 29)
    text = "Do not reply to this. Share your OTP with the caller now."
    s = text.index("Share")
    assert not rules.negated(text, s, s + 15)  # the negation is in the previous sentence


def test_collect_request_mention_is_caution_not_floor():
    t = "You have a collect request of Rs 250 from Ramesh Kumar for 'groceries' on Google Pay. Approve only if you know the sender."
    flags, _, _ = rules.check(t)
    assert "upi_collect" not in {f["id"] for f in flags if f["hit"]}
    assert any("collect request" in n for n in flags[0]["notes"])
    assert "upi_collect" in hits("Accept the collect request from refund.help@ybl to receive your cashback of Rs 500")


@pytest.mark.parametrize("text", [
    "This is Inspector Sharma from Mumbai Police. A parcel in your name contains drugs. Join the video call now.",
    "An FIR has been registered against your Aadhaar for money laundering.",
    "Customs has seized a parcel with MDMA in your name",
])
def test_threat_and_extortion(text):
    assert "threat" in hits(text)


def test_emoji_prize_hype():
    assert {"money_lure", "format_anomaly", "prize_hype"} <= hits("🎉🎉🎉 You won!!! 🎁")
    assert "prize_hype" not in hits("Congrats on the new job! Party soon?")


def test_devanagari_key_phrases():
    assert "urgency" in hits("आपका बैंक खाता बंद हो जाएगा। तुरंत KYC अपडेट करें")
    assert "threat" in hits("आप डिजिटल अरेस्ट में हैं")


def test_pin_to_receive_money():
    assert "upi_collect" in hits("I have sent a request for Rs 3500, just approve it with your PIN to get money.")
    assert "upi_collect" in hits("Don't worry sir, just enter your UPI PIN to receive the refund")
    assert "upi_collect" not in hits("Never enter your UPI PIN to receive money. A PIN is only needed to send money.")


@pytest.mark.parametrize("text", [
    "Tumhari video mere paas hai. 5000 bhejo warna sab ko bhej dunga",
    "tere private photos mere paas hai, 10000 bhej warna viral kar dunga",
    "Pay now or your photos will be sent to all your contacts",
])
def test_extortion_is_a_floor_rule(text):
    from app.services.analyzer import SAFETY_FLOOR_RULES
    assert "extortion" in hits(text) and "extortion" in SAFETY_FLOOR_RULES
