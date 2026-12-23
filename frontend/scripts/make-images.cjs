// Renders the PWA icons and the 1200x630 social preview image from inline HTML/SVG.
// Run: node scripts/make-images.cjs   (needs Playwright + Chromium; not part of the build)
const { chromium } = require("playwright");
const path = require("path");

const OUT = path.join(__dirname, "..", "public");
const shield = (stroke = 2) => `<path d="M16 5l9 3.5v6.8c0 5.6-3.8 10-9 11.7-5.2-1.7-9-6.1-9-11.7V8.5L16 5z" fill="none" stroke="#f6f5f1" stroke-width="${stroke}"/><rect x="11" y="15" width="10" height="2.4" fill="#c42a1f"/>`;
// "any" icon: the favicon; "maskable": same mark inside the 80% safe zone on a full-bleed background
const icon = (maskable) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="100%" height="100%">
  <rect width="32" height="32" ${maskable ? "" : 'rx="4"'} fill="#17181b"/>
  <g transform="${maskable ? "translate(4.8 4.8) scale(0.7)" : ""}">${shield()}</g></svg>`;

const og = `<div style="width:1200px;height:630px;background:#f6f5f1;font-family:'IBM Plex Sans',system-ui,sans-serif;display:flex;flex-direction:column;justify-content:space-between;padding:72px;box-sizing:border-box;border-top:14px solid #17181b">
  <div style="display:flex;align-items:center;gap:20px"><div style="width:72px;height:72px">${icon(false)}</div>
    <span style="font-size:44px;font-weight:600;color:#17181b">ScamShield</span>
    <span style="font-size:20px;border:2px solid #17181b;padding:2px 10px;color:#17181b;font-family:monospace">IN</span></div>
  <div style="font-size:58px;line-height:1.15;font-weight:600;color:#17181b;max-width:1000px">Is this SMS a scam? Paste it and check before you click, pay or share a code.</div>
  <div style="display:flex;gap:16px;font-size:24px;color:#45474d">
    <span style="background:#f6dcd7;color:#c42a1f;padding:6px 14px;font-weight:600">Scam</span>
    <span style="background:#f5e5c6;color:#a86400;padding:6px 14px;font-weight:600">Suspicious</span>
    <span style="background:#dbe9dd;color:#3b7148;padding:6px 14px;font-weight:600">Safe</span>
    <span style="margin-left:auto;align-self:center">UPI IDs · links · Hinglish · free</span></div></div>`;

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage();
  for (const [name, size, mask] of [["icon-192.png", 192, false], ["icon-512.png", 512, false], ["maskable-512.png", 512, true], ["apple-touch-icon.png", 180, false]]) {
    await p.setViewportSize({ width: size, height: size });
    await p.setContent(`<body style="margin:0">${icon(mask)}</body>`);
    await p.screenshot({ path: path.join(OUT, "icons", name), omitBackground: !mask });
  }
  await p.setViewportSize({ width: 1200, height: 630 });
  await p.setContent(`<body style="margin:0">${og}</body>`);
  await p.screenshot({ path: path.join(OUT, "og-image.png") });
  await b.close();
  console.log("wrote public/icons/*.png and public/og-image.png");
})();
