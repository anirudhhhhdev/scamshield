// Copies the text reader (tesseract.js, Apache-2.0; language files, MIT) from node_modules into public/,
// so the site serves it itself: no other company sees who reads a screenshot. Runs before dev and build.
import { cpSync, mkdirSync, readFileSync, readdirSync, rmSync } from "node:fs";

const root = new URL("../", import.meta.url);
const version = JSON.parse(readFileSync(new URL("node_modules/tesseract.js/package.json", root), "utf8")).version;
const assets = new URL("public/assets/", root);
const out = new URL(`ocr-${version}/`, assets);

mkdirSync(out, { recursive: true });
for (const d of readdirSync(assets)) if (d.startsWith("ocr-") && d !== `ocr-${version}`) rmSync(new URL(d, assets), { recursive: true });
cpSync(new URL("node_modules/tesseract.js/dist/worker.min.js", root), new URL("worker.min.js", out));
// the reader picks one of these three, depending on what the phone's processor can do
for (const kind of ["", "-simd", "-relaxedsimd"]) {
  const f = `tesseract-core${kind}-lstm.wasm.js`;
  cpSync(new URL(`node_modules/tesseract.js-core/${f}`, root), new URL(f, out));
}
const data = new URL("node_modules/@tesseract.js-data/", root);
for (const lang of readdirSync(data)) {
  const f = `${lang}.traineddata.gz`;
  cpSync(new URL(`${lang}/4.0.0_best_int/${f}`, data), new URL(f, out));
}
console.log(`text reader ${version} copied`);
