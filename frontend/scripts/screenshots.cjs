// Regenerates README / landing-page screenshots and checks every page at 375 px for horizontal overflow.
// Needs: backend on :8001 with the demo seeded, `npx vite preview` on :5173. Run: node scripts/screenshots.cjs
const { chromium } = require("playwright");
const path = require("path");

const BASE = process.env.BASE ?? "http://localhost:5173";
const ROOT = path.join(__dirname, "..", "..");
const DOCS = path.join(ROOT, "docs", "screenshots");
const PUB = path.join(__dirname, "..", "public", "screenshots");
const KYC = "KYC block";

async function checkSample(page) {
  await page.getByRole("button", { name: KYC }).click();
  await page.getByTestId("check-now").click();
  await page.getByTestId("simple-verdict").waitFor();
  // show only the checker: the sections below it (with the old screenshot) are not part of the picture
  await page.evaluate(() => document.querySelectorAll(".land-main > .section, .site-foot").forEach((e) => e.remove()));
  await page.waitForTimeout(300);
}

(async () => {
  const b = await chromium.launch();
  // desktop, guest, landing page
  const d = await b.newPage({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 2 });
  await d.goto(BASE + "/");
  await checkSample(d);
  await d.getByTestId("message-input").scrollIntoViewIfNeeded();
  await d.evaluate(() => window.scrollTo(0, document.querySelector(".check-grid").getBoundingClientRect().top + window.scrollY - 16));
  await d.screenshot({ path: path.join(PUB, "check-desktop.png") });
  await d.screenshot({ path: path.join(DOCS, "check-scam.png") });

  // signed in as the demo account
  await d.goto(BASE + "/");
  await d.getByTestId("try-demo").click();
  await d.waitForURL("**/app");
  await d.goto(BASE + "/app/insights");
  await d.waitForSelector(".recharts-surface", { timeout: 15000 }).catch(() => undefined);
  await d.waitForTimeout(800);
  await d.screenshot({ path: path.join(DOCS, "insights.png") });
  await d.goto(BASE + "/app/links");
  await d.getByTestId("lookup-input").fill("sbi.kyc.refund@okaxls");
  await d.getByTestId("lookup-submit").click();
  await d.getByTestId("lookup-risk").waitFor();
  await d.screenshot({ path: path.join(DOCS, "upi-checker.png") });
  await d.goto(BASE + "/app/model");
  await d.waitForTimeout(800);
  await d.screenshot({ path: path.join(DOCS, "model-card.png") });

  // mobile 375 px
  const m = await b.newPage({ viewport: { width: 375, height: 760 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
  await m.goto(BASE + "/");
  await checkSample(m);
  await m.evaluate(() => document.querySelector("[data-testid=verdict-panel]").scrollIntoView());
  await m.screenshot({ path: path.join(PUB, "check-mobile.png") });
  await m.screenshot({ path: path.join(DOCS, "mobile-check.png") });

  // 375 px overflow audit, guest pages then demo pages
  const report = [];
  const audit = async (p, url) => {
    await p.goto(BASE + url);
    await p.waitForTimeout(700);
    const w = await p.evaluate(() => document.documentElement.scrollWidth);
    report.push(`${url.padEnd(16)} scrollWidth=${w} ${w > 375 ? "OVERFLOW" : "ok"}`);
  };
  for (const u of ["/", "/login", "/privacy", "/model", "/help"]) await audit(m, u);
  await m.goto(BASE + "/");
  await m.getByTestId("try-demo").click();
  await m.waitForURL("**/app");
  for (const u of ["/app", "/app/links", "/app/reports", "/app/history", "/app/insights", "/app/model", "/app/account"]) await audit(m, u);
  console.log(report.join("\n"));
  await b.close();
})();
