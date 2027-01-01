"""End-to-end journey through the real UI (headless Chromium).

Run via ./e2e/run_e2e.sh, or against already-running servers:
    E2E_BASE_URL=http://127.0.0.1:5173 python -m pytest e2e/test_e2e.py -q

Screenshots are made separately by frontend/scripts/screenshots.cjs.
"""
import os
import re
import uuid

import pytest
from playwright.sync_api import Page, expect, sync_playwright

BASE = os.environ.get("E2E_BASE_URL", "http://127.0.0.1:5173")

KYC_SCAM = ("Dear SBI customer, your YONO account will be blocked today due to pending KYC. "
            "Update PAN immediately at http://sbi-kyc-verify.xyz/login or call our KYC officer.")
LEGIT_OTP = ("482913 is your OTP for a transaction of Rs 2,340.00 at Swiggy on HDFC Bank card XX4410. "
             "Valid for 10 mins. Do not share it with anyone.")
PHONE = "98" + str(uuid.uuid4().int)[:8]


@pytest.fixture(scope="module")
def page():
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or None)
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        pg = ctx.new_page()
        pg.set_default_timeout(15000)
        yield pg
        browser.close()


def nav(page: Page, label: str):
    page.locator("aside.side nav").get_by_role("link", name=label).click()


def details(page: Page):
    """Open the collapsed 'Technical details' of the current result."""
    d = page.get_by_test_id("tech-details")
    if d.get_attribute("open") is None:
        d.locator("summary").click()


def test_guest_check_on_landing_page(page: Page):
    page.goto(BASE)
    expect(page.get_by_test_id("try-demo")).to_be_visible()
    expect(page.get_by_test_id("save-check")).to_have_count(0)  # guests cannot save
    page.get_by_test_id("message-input").fill(KYC_SCAM)
    page.get_by_test_id("check-now").click()
    expect(page.get_by_test_id("verdict")).to_have_text("Potential scam")
    expect(page.get_by_test_id("simple-verdict")).to_contain_text("1930")
    expect(page.get_by_test_id("share-warning")).to_be_visible()
    expect(page.get_by_test_id("why")).to_contain_text("What we noticed")
    expect(page.get_by_test_id("disclaimer")).to_contain_text("cannot guarantee")
    expect(page.get_by_test_id("features")).to_be_visible()
    expect(page.get_by_test_id("safety-info")).to_contain_text("1930")


def test_message_in_telugu(page: Page):
    page.goto(BASE)
    page.get_by_test_id("message-input").fill("అభినందనలు! మీరు రూ.25 లక్షల లాటరీ గెలుచుకున్నారు. ప్రాసెసింగ్ ఫీజు రూ.5000 చెల్లించండి: 9876543210")
    page.get_by_test_id("check-now").click()
    expect(page.get_by_test_id("verdict")).to_have_text("Potential scam")
    details(page)
    expect(page.get_by_test_id("native-note")).to_contain_text("Telugu")
    page.get_by_test_id("message-input").fill("నేను సాయంత్రం ఇంటికి వస్తున్నాను, అన్నం ఉంచు అమ్మా")
    page.get_by_test_id("check-now").click()
    expect(page.get_by_test_id("verdict")).to_contain_text("Uncertain")
    expect(page.get_by_test_id("reason")).to_contain_text("checks for Telugu are basic")


def test_check_a_screenshot(page: Page):
    """Reads a picture in the real browser, under the real security policy, without uploading it."""
    shot = page.context.new_page()
    shot.set_viewport_size({"width": 540, "height": 600})
    shot.set_content("<body style='background:#0b141a;color:#e9edef;font:20px sans-serif;padding:20px'><p>+91 98765 43210</p>"
                     f"<p style='background:#202c33;padding:12px'>{KYC_SCAM}</p><small>10:41 am</small>")
    picture = shot.screenshot()
    shot.close()
    page.goto(BASE)
    sent = []
    page.on("request", lambda r: sent.append(r) if r.method == "POST" else None)
    page.get_by_test_id("screenshot-input").set_input_files({"name": "s.png", "mimeType": "image/png", "buffer": picture})
    expect(page.get_by_test_id("ocr-status")).to_contain_text("Text copied", timeout=60000)
    expect(page.get_by_test_id("message-input")).to_have_value(re.compile("YONO account will be blocked today"))
    expect(page.get_by_test_id("sender-input")).to_have_value("+91 98765 43210")
    expect(page.get_by_test_id("verdict")).to_have_text("Potential scam")
    assert sent and all("/api/" in r.url and "image" not in (r.headers.get("content-type") or "") and len(r.post_data or "") < 5000
                        for r in sent if "/api/" in r.url)
    assert all(r.url.startswith(BASE) for r in sent)
    page.get_by_test_id("screenshot-input").set_input_files({"name": "a.pdf", "mimeType": "application/pdf", "buffer": b"%PDF"})
    expect(page.get_by_test_id("ocr-status")).to_contain_text("not a picture")


def test_help_page(page: Page):
    page.goto(BASE)
    page.get_by_test_id("message-input").fill(KYC_SCAM)
    page.get_by_test_id("check-now").click()
    page.get_by_test_id("get-help").click()
    expect(page.get_by_test_id("call-1930")).to_have_attribute("href", "tel:1930")
    page.get_by_test_id("case-app").click()
    expect(page.get_by_test_id("help-steps")).to_contain_text("flight mode")
    posts = []
    page.on("request", lambda r: posts.append(r.url) if r.method == "POST" else None)
    page.get_by_test_id("complaint-amount").fill("12,500")
    page.get_by_test_id("complaint-paidBy").select_option("UPI")
    page.get_by_test_id("complaint-txn").fill("436512345678")
    text = page.get_by_test_id("complaint-text")
    expect(text).to_contain_text("Rs 12,500")
    expect(text).to_contain_text("YONO account")  # the message that was checked is already filled in
    page.context.grant_permissions(["clipboard-read", "clipboard-write"])
    page.get_by_test_id("copy-complaint").click()
    assert "436512345678" in page.evaluate("navigator.clipboard.readText()")
    assert not posts  # nothing typed here is sent


def test_phone_screen_has_no_sideways_scroll(page: Page):
    page.set_viewport_size({"width": 375, "height": 800})
    page.goto(BASE)
    page.get_by_test_id("message-input").fill(KYC_SCAM)
    page.get_by_test_id("check-now").click()
    expect(page.get_by_test_id("verdict")).to_have_text("Potential scam")
    assert page.evaluate("document.documentElement.scrollWidth") <= 375
    page.goto(BASE + "/help")
    expect(page.get_by_test_id("help")).to_be_visible()
    assert page.evaluate("document.documentElement.scrollWidth") <= 375
    page.set_viewport_size({"width": 1440, "height": 900})


def test_security_headers_do_not_break_the_page(page: Page):
    blocked = []
    page.on("console", lambda m: blocked.append(m.text) if "Content Security Policy" in m.text else None)
    r = page.goto(BASE)
    assert "default-src 'self'" in r.headers["content-security-policy"]
    page.goto(BASE + "/model")
    expect(page.get_by_test_id("whole-system")).to_be_visible()
    assert not blocked, blocked


def test_full_journey(page: Page):
    # --- register
    page.goto(BASE + "/login?mode=register")
    page.fill("input[name=name]", "E2E Tester")
    page.fill("input[name=email]", f"e2e_{uuid.uuid4().hex[:8]}@example.com")
    page.fill("input[name=password]", "secret123")
    page.get_by_test_id("auth-submit").click()
    page.wait_for_url("**/app")
    expect(page.get_by_test_id("message-input")).to_be_visible()

    # --- KYC scam: live verdict after a pause in typing
    page.get_by_test_id("message-input").fill(KYC_SCAM)
    page.get_by_test_id("sender-input").fill("+91 70112 23344")
    expect(page.get_by_test_id("verdict")).to_have_text("Potential scam")
    details(page)
    expect(page.get_by_test_id("category")).to_contain_text("KYC")
    marks = page.get_by_test_id("preview").locator("mark")
    expect(marks.first).to_be_visible()
    assert marks.count() >= 3
    assert page.get_by_test_id("preview").locator("mark[data-source=rule]").count() >= 1
    expect(page.locator('[data-flag=risky_link][data-hit=true]')).to_be_visible()
    expect(page.get_by_test_id("confidence")).to_contain_text("high")
    page.get_by_test_id("save-check").click()
    expect(page.get_by_test_id("toast").last).to_contain_text("Potential scam")

    # --- legit OTP -> Safe
    page.get_by_test_id("message-input").fill(LEGIT_OTP)
    page.get_by_test_id("sender-input").fill("VM-HDFCBK")
    expect(page.get_by_test_id("verdict")).to_have_text("Likely legitimate")
    # the advice line once took the dark chart-tooltip background and could not be read
    expect(page.get_by_text("Still, never share an OTP or PIN")).to_have_css("background-color", "rgba(0, 0, 0, 0)")
    page.get_by_test_id("save-check").click()
    expect(page.get_by_test_id("toast").last).to_contain_text("Likely legitimate")

    # --- a fragment the model should not judge: too short for live analysis, so press Check
    page.get_by_test_id("message-input").fill("ok bhai")
    page.get_by_test_id("sender-input").fill("")
    page.get_by_test_id("check-now").click()
    expect(page.get_by_test_id("verdict")).to_have_text("Uncertain. Treat it with caution")
    details(page)
    expect(page.locator("[data-reason=too_short]")).to_be_visible()

    # --- lookalike UPI ID
    nav(page, "UPI & Links")
    page.get_by_test_id("lookup-input").fill("hello there friend")  # not a link: no all-clear
    page.get_by_test_id("lookup-submit").click()
    expect(page.get_by_role("alert")).to_contain_text("does not look like a link")
    expect(page.get_by_test_id("lookup-risk")).to_have_count(0)
    page.get_by_test_id("lookup-input").fill("sbi.refund@okaxls")
    page.get_by_test_id("lookup-submit").click()
    expect(page.get_by_test_id("lookup-risk")).to_have_text("High risk")
    expect(page.locator("[data-flag=lookalike_psp]")).to_contain_text("okaxis")
    expect(page.locator("[data-flag=bait_word]")).to_be_visible()

    # --- report a phone number: a brand-new account's report is kept but not counted (B10)
    nav(page, "Reports")
    page.get_by_test_id("kind-phone").click()
    page.get_by_test_id("report-value").fill(PHONE)
    page.get_by_test_id("report-category").select_option("kyc_bank")
    page.get_by_test_id("report-submit").click()
    expect(page.get_by_test_id("report-msg")).to_contain_text("not counted yet")

    # --- history shows the 2 saved checks, with the OTP masked (B11)
    nav(page, "History")
    expect(page.get_by_test_id("history-total")).to_have_text("2 checks")
    expect(page.get_by_test_id("history-row")).to_have_count(2)
    page.get_by_test_id("history-row").first.click()
    expect(page.locator("tr.open .preview")).to_contain_text("••••••")
    expect(page.locator("tr.open .preview")).not_to_contain_text("482913")

    # --- insights renders charts
    nav(page, "Insights")
    expect(page.get_by_test_id("stats")).to_contain_text("50%")
    expect(page.get_by_test_id("chart-per-day").locator(".recharts-bar-rectangle").first).to_be_attached()
    expect(page.get_by_test_id("model-summary")).to_contain_text("synthetic")

    # --- model card labels synthetic data and shows limitations
    nav(page, "Model")
    expect(page.get_by_test_id("synthetic-warning")).to_be_visible()
    expect(page.get_by_test_id("datasets")).to_contain_text("uci_sms_spam")
    expect(page.get_by_test_id("limitations")).to_contain_text("synthetic")

    # --- account: download data is offered; delete needs the typed word
    nav(page, "Account")
    expect(page.get_by_test_id("export")).to_be_visible()
    expect(page.get_by_test_id("delete-account")).to_be_disabled()


def test_demo_account(page: Page):
    page.goto(BASE + "/app/account")
    page.locator("aside.side").get_by_role("button", name="Sign out").click()
    page.goto(BASE)
    page.get_by_test_id("try-demo").click()
    page.wait_for_url("**/app")
    expect(page.get_by_test_id("demo-banner")).to_contain_text("resets automatically")
    nav(page, "Insights")
    expect(page.get_by_test_id("demo-data-tag")).to_be_visible()
    expect(page.get_by_test_id("stats")).to_contain_text(re.compile(r"\d+%"))

    # --- delete with confirmation (demo history)
    nav(page, "History")
    expect(page.get_by_test_id("history-row").first).to_be_visible()
    total = page.get_by_test_id("history-total").inner_text()
    page.get_by_role("button", name="Delete check").first.click()
    page.get_by_role("button", name="Cancel").click()
    expect(page.get_by_test_id("history-total")).to_have_text(total)
    page.get_by_role("button", name="Delete check").first.click()
    page.get_by_test_id("confirm-delete").click()
    expect(page.get_by_test_id("toast").last).to_contain_text("deleted")
    expect(page.get_by_test_id("history-total")).not_to_have_text(total)
