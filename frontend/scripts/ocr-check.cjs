/* Measures the screenshot reader on made-up phone screenshots, in the real website (SYNTHETIC pictures).
 *
 *   npm install --prefix /tmp/fonts @fontsource/noto-sans-telugu ...   (one Noto font per script, only to draw the pictures)
 *   FONTS=/tmp/fonts SITE=http://127.0.0.1:5173 node scripts/ocr-check.cjs [eng tel ...]
 *
 * Each message in ocr-messages.json is drawn as a chat bubble 1080 pixels wide (light, dark) and 480 pixels wide with
 * strong JPEG compression (small), read through
 * the "Check a screenshot" button, and compared with the original: share of characters that are right, and
 * whether the API gives the same answer for the text that was read as for the original text.
 * Real screenshots (other fonts, compression, photos of a screen) will read worse. */
const { chromium } = require("playwright");
const fs = require("fs"), path = require("path");
const FONTS = process.env.FONTS, SITE = process.env.SITE ?? "http://127.0.0.1:5173";
const { messages } = JSON.parse(fs.readFileSync(path.join(__dirname, "ocr-messages.json"), "utf8"));
const LANGS = process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(messages);
const OUT = process.env.OUT;

function distance(a, b) {
  let row = Array.from({ length: b.length + 1 }, (_, i) => i);
  for (let i = 1; i <= a.length; i++) {
    let prev = row[0]; row[0] = i;
    for (let j = 1; j <= b.length; j++) [prev, row[j]] = [row[j], Math.min(row[j] + 1, row[j - 1] + 1, prev + (a[i - 1] !== b[j - 1]))];
  }
  return row[b.length];
}
const plain = (t) => t.normalize("NFC").replace(/[\u200b-\u200f]/g, "").replace(/\s+/g, " ").trim();
const esc = (t) => t.replace(/&/g, "&amp;").replace(/</g, "&lt;");

function html(text, dark, lang) {
  const css = fs.readdirSync(path.join(FONTS, "node_modules/@fontsource"))
    .map((f) => `<link rel=stylesheet href="file://${FONTS}/node_modules/@fontsource/${f}/400.css">`).join("");
  const [bg, bubble, ink] = dark ? ["#0b141a", "#202c33", "#e9edef"] : ["#efeae2", "#ffffff", "#111b21"];
  return `${css}<body style="margin:0;background:${bg};color:${ink};font:16px/1.5 'Noto Sans','Noto Sans Devanagari','Noto Sans Bengali','Noto Sans Telugu','Noto Sans Tamil','Noto Sans Gujarati','Noto Sans Kannada','Noto Sans Oriya','Noto Sans Malayalam','Noto Sans Gurmukhi','Noto Naskh Arabic'">
    <div style="padding:6px 14px;font-size:12px">10:42 <span style="float:right">4G 87%</span></div>
    <div style="padding:10px 14px;background:${bubble};font-weight:600">+91 98765 43210</div>
    <div dir="${lang === "urd" ? "rtl" : "ltr"}" style="margin:16px 40px 200px 12px;padding:8px 12px;border-radius:8px;background:${bubble}">${esc(text)}
      <div style="font-size:11px;opacity:.6;text-align:right">10:41 am</div></div>`;
}

(async () => {
  const browser = await chromium.launch();
  const phone = await browser.newPage({ viewport: { width: 360, height: 640 }, deviceScaleFactor: 3 });
  const small = await browser.newPage({ viewport: { width: 360, height: 640 }, deviceScaleFactor: 480 / 360 });
  const site = await browser.newPage();
  const problems = [];
  site.on("console", (m) => { if (m.type() === "error") problems.push(m.text()); });
  await site.goto(SITE);
  const verdict = async (text) => {
    const r = await site.request.post(`${SITE}/api/check/analyze`, { data: { text } });
    const a = await r.json();
    return a.status === "decided" ? a.verdict : "Uncertain";
  };
  const rows = [];
  for (const lang of LANGS) {
    for (const [i, raw] of messages[lang].entries()) for (const look of ["light", "dark", "small"]) {
      const text = raw.replace(/\s+/g, " ");
      const page = path.join(FONTS, `shot-${process.pid}.html`);
      fs.writeFileSync(page, `<!doctype html><meta charset=utf-8>${html(text, look === "dark", lang)}`);
      await phone.goto(`file://${page}`); await phone.evaluate(() => document.fonts.ready);
      const pic = look === "small" ? await small.goto(`file://${page}`).then(() => small.evaluate(() => document.fonts.ready))
        .then(() => small.screenshot({ type: "jpeg", quality: 40 })) : await phone.screenshot();
      if (OUT && i === 0) fs.writeFileSync(path.join(OUT, `${lang}-${look}.${look === "small" ? "jpg" : "png"}`), pic);
      await site.getByTestId("ocr-language").selectOption(lang);
      const box = site.getByTestId("message-input");
      await box.fill("");
      const t0 = Date.now();
      await site.getByTestId("screenshot-input").setInputFiles({ name: "s", mimeType: look === "small" ? "image/jpeg" : "image/png", buffer: pic });
      await site.waitForFunction(() => /copied|hard to read|No readable|could not|not a picture/.test(document.querySelector("[data-testid=ocr-status]").textContent), null, { timeout: 90000 });
      const seconds = (Date.now() - t0) / 1000, got = await box.inputValue();
      const a = plain(text), b = plain(got);
      rows.push({ lang, message: i, look, chars: a.length, errors: distance(a, b), seconds, before: await verdict(text), after: await verdict(got || "-") });
      if (process.env.SHOW) console.log(lang, i, look, "\n ", a, "\n ", b);
    }
    const r = rows.filter((x) => x.lang === lang), sum = (k, q = r) => q.reduce((n, x) => n + x[k], 0);
    const right = ["light", "dark", "small"].map((l) => { const q = r.filter((x) => x.look === l); return `${l} ${(100 * Math.max(0, 1 - sum("errors", q) / sum("chars", q))).toFixed(1)}%`; });
    console.log(lang, "characters right:", right.join(", "), "|",
      `same answer ${r.filter((x) => x.before === x.after).length}/${r.length}`, `average ${(sum("seconds") / r.length).toFixed(1)} s`);
  }
  if (process.env.SAVE) fs.writeFileSync(process.env.SAVE, JSON.stringify(rows, null, 1) + "\n");
  console.log("browser errors:", problems.length ? problems : "none");
  await browser.close();
})();
