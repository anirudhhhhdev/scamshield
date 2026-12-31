// Accessibility audit: runs axe-core (WCAG 2.0/2.1 A + AA rules) on every page, as a guest and as the demo user.
// Usage: BASE=http://localhost:5173 AXE=/path/to/axe.min.js node scripts/a11y-audit.cjs
// AXE defaults to node_modules/axe-core/axe.min.js (install with `npm i --no-save axe-core`).
// Prints one line per page and the details of each violation; exits 1 if any page has a violation.
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const BASE = process.env.BASE || "http://localhost:5173";
const AXE = process.env.AXE || path.join(__dirname, "..", "node_modules", "axe-core", "axe.min.js");
const axeSource = fs.readFileSync(AXE, "utf8");

async function audit(page, url, prep) {
  await page.goto(BASE + url);
  await page.waitForLoadState("networkidle");
  if (prep) await prep(page);
  await page.addScriptTag({ content: axeSource });
  const res = await page.evaluate(async () =>
    // eslint-disable-next-line no-undef
    await axe.run(document, { runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"] } }));
  return res.violations.map((v) => ({
    id: v.id, impact: v.impact, help: v.help,
    nodes: v.nodes.slice(0, 5).map((n) => n.target.join(" ") + "  " + (n.failureSummary || "").split("\n").slice(1, 2).join("").trim()),
    count: v.nodes.length,
  }));
}

const SCAM = "Dear customer your SBI account will be blocked today. Update KYC at http://sbi-kyc.xyz and share OTP";

async function run(browser, name, viewport) {
  // bypassCSP: the audit injects axe-core, which the site's own Content-Security-Policy would block
  const p = await browser.newPage({ viewport, bypassCSP: true });
  const lines = [];
  let total = 0;
  const report = async (url, label = url, prep) => {
    const v = await audit(p, url, prep);
    total += v.length;
    lines.push(`${`${name} ${label}`.padEnd(22)} ${v.length ? v.length + " violation(s)" : "ok"}`);
    for (const x of v) lines.push(`   - [${x.impact}] ${x.id}: ${x.help} (${x.count} element(s))`, ...x.nodes.map((n) => "       " + n));
  };
  await report("/");
  await report("/forgot-password");
  await report("/reset-password#token=x", "/reset-password");
  await report("/", "/ (result)", async (pg) => {
    await pg.getByTestId("message-input").fill(SCAM);
    await pg.getByTestId("simple-verdict").waitFor({ timeout: 30000 });
  });
  for (const u of ["/login", "/privacy", "/model", "/help"]) await report(u);
  await p.goto(BASE + "/");
  await p.getByTestId("try-demo").click();
  await p.waitForURL("**/app", { timeout: 60000 });
  for (const u of ["/app", "/app/links", "/app/reports", "/app/history", "/app/insights", "/app/model", "/app/account"]) await report(u);
  return { lines, total };
}

(async () => {
  const b = await chromium.launch();
  const results = await Promise.all([
    run(b, "desktop", { width: 1280, height: 800 }),
    run(b, "mobile", { width: 375, height: 760 }),
  ]);
  await b.close();
  const total = results.reduce((n, r) => n + r.total, 0);
  console.log(results.flatMap((r) => r.lines).join("\n"));
  console.log(total ? `\n${total} violation group(s)` : "\nno violations");
  process.exit(total ? 1 : 0);
})();
