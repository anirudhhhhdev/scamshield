/** Reads the text in a screenshot, on this device. The picture is never sent anywhere. */
import type { Worker } from "tesseract.js";

declare const __OCR_DIR__: string;

/** What to look for in the picture. Every choice except English also reads English words. */
export const OCR_LANGS: { code: string; label: string }[] = [
  { code: "eng", label: "English / Hinglish" },
  { code: "hin", label: "Hindi (हिन्दी)" },
  { code: "ben", label: "Bengali (বাংলা)" },
  { code: "mar", label: "Marathi (मराठी)" },
  { code: "tel", label: "Telugu (తెలుగు)" },
  { code: "tam", label: "Tamil (தமிழ்)" },
  { code: "guj", label: "Gujarati (ગુજરાતી)" },
  { code: "urd", label: "Urdu (اردو)" },
  { code: "kan", label: "Kannada (ಕನ್ನಡ)" },
  { code: "ori", label: "Odia (ଓଡ଼ିଆ)" },
  { code: "mal", label: "Malayalam (മലയാളം)" },
  { code: "pan", label: "Punjabi (ਪੰਜਾਬੀ)" },
];

export const MAX_FILE_MB = 15;
const MAX_PIXELS = 5_000_000; // enough for a full-page screenshot, small enough for a cheap phone
const MIN_WIDTH = 1000; // small pictures (forwarded on WhatsApp) are enlarged: tiny letters read badly
const MIN_LINE_CONFIDENCE = 45; // icons, avatars and wallpaper come out as low-confidence rubbish

export type OcrLine = { text: string; words: { confidence: number }[] };
export type OcrResult = { text: string; confidence: number; sender?: string };
export type Progress = { step: "loading" | "reading"; done: number };

/** Factor that brings a picture to a readable but not too large size. */
export function scaleFor(w: number, h: number): number {
  const up = w < MIN_WIDTH ? Math.min(3, MIN_WIDTH / w) : 1;
  return Math.min(up, Math.sqrt(MAX_PIXELS / (w * h)));
}

/** Grey, and dark-mode pictures turned to dark letters on white: that is what the reader was trained on. */
export function toGrey(px: Uint8ClampedArray): void {
  let sum = 0;
  for (let i = 0; i < px.length; i += 4) {
    const g = 0.299 * px[i] + 0.587 * px[i + 1] + 0.114 * px[i + 2];
    px[i] = px[i + 1] = px[i + 2] = g;
    sum += g;
  }
  if (sum / (px.length / 4) < 110) for (let i = 0; i < px.length; i += 4) px[i] = px[i + 1] = px[i + 2] = 255 - px[i];
}

const CLOCK = /^[^\p{L}\p{M}\p{N}]*\d{1,2}[:.]\d{2}(?!.*[\p{L}\p{M}]{4})/u; // "10:42 4G 87%", "10:41 am": the phone's clock or the time of a message
const NUMBER_ONLY = /^[^\p{L}\p{M}\p{N}+]*(\+?\d[\d\s-]{8,15}\d)[^\p{L}\p{M}\p{N}]*$/u;

/** Keep the lines the reader was fairly sure about, without the clock. A phone number at the top is the sender. */
export function cleanLines(lines: OcrLine[]): OcrResult {
  const good = lines
    // the reader's own figure for a line is that of its worst word, so use the average of the words
    .map((l) => ({ text: l.text.replace(/\s+/g, " ").trim(), confidence: l.words.reduce((n, w) => n + w.confidence, 0) / (l.words.length || 1) }))
    .filter((l) => l.confidence >= MIN_LINE_CONFIDENCE && (l.text.match(/[\p{L}\p{M}\p{N}]/gu)?.length ?? 0) >= 3 && !CLOCK.test(l.text));
  const sender = good.length > 1 ? good[0].text.match(NUMBER_ONLY)?.[1] : undefined;
  if (sender) good.shift();
  const chars = good.reduce((n, l) => n + l.text.length, 0);
  return { // a line in a picture ends where the bubble ends, not where the sentence does: join with spaces
    sender,
    text: good.map((l) => l.text).join(" ").slice(0, 2000),
    confidence: chars ? good.reduce((n, l) => n + l.confidence * l.text.length, 0) / chars : 0,
  };
}

async function prepare(file: Blob): Promise<HTMLCanvasElement> {
  const img = await createImageBitmap(file);
  const k = scaleFor(img.width, img.height);
  const canvas = document.createElement("canvas");
  canvas.width = Math.max(1, Math.round(img.width * k));
  canvas.height = Math.max(1, Math.round(img.height * k));
  const ctx = canvas.getContext("2d", { willReadFrequently: true })!;
  ctx.fillStyle = "#fff"; // see-through PNGs would come out black
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  ctx.imageSmoothingQuality = "high";
  ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
  img.close();
  const data = ctx.getImageData(0, 0, canvas.width, canvas.height);
  toGrey(data.data);
  ctx.putImageData(data, 0, 0);
  return canvas;
}

let current: { lang: string; worker: Promise<Worker> } | null = null;
let onProgress: ((p: Progress) => void) | null = null;

async function start(lang: string): Promise<Worker> {
  const { createWorker, OEM } = await import("tesseract.js"); // downloaded only when somebody reads a picture
  const dir = new URL(__OCR_DIR__, window.location.href).href;
  // English comes first because the other language files misread digits such as "1"
  return createWorker(lang === "eng" ? "eng" : ["eng", lang], OEM.LSTM_ONLY, {
    workerPath: `${dir}/worker.min.js`, corePath: dir, langPath: dir,
    workerBlobURL: false, // the security policy allows workers only from this site
    cacheMethod: "none", // the service worker already keeps the files
    logger: (m) => onProgress?.(m.status === "recognizing text" ? { step: "reading", done: m.progress } : { step: "loading", done: 0 }),
    errorHandler: () => undefined, // the promise below is rejected as well
  });
}

export async function readImage(file: Blob, lang: string, progress: (p: Progress) => void): Promise<OcrResult> {
  onProgress = progress;
  progress({ step: "loading", done: 0 });
  const canvas = await prepare(file);
  if (current?.lang !== lang) {
    void stopReader();
    current = { lang, worker: start(lang) };
  }
  const mine = current!;
  try {
    const worker = await mine.worker;
    const { data } = await worker.recognize(canvas, {}, { text: false, blocks: true });
    return cleanLines((data.blocks ?? []).flatMap((b) => b.paragraphs.flatMap((p) => p.lines)));
  } catch (e) {
    if (current === mine) current = null; // a failed download can be tried again
    throw e;
  }
}

/** Free the memory (about 100 MB while reading). */
export async function stopReader(): Promise<void> {
  const old = current;
  current = null;
  await old?.worker.then((w) => w.terminate()).catch(() => undefined);
}
