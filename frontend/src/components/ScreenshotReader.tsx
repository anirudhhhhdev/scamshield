import { useEffect, useRef, useState } from "react";
import { ImageUp } from "lucide-react";
import { MAX_FILE_MB, OCR_LANGS, type Progress, readImage, stopReader } from "../lib/ocr";

type Props = { file: File | null; onFile: (f: File | null) => void; onText: (text: string, sender?: string) => void };
const LOW_CONFIDENCE = 70;

/** "Check a screenshot": reads the words in a picture on this device and puts them in the message box. */
export default function ScreenshotReader({ file, onFile, onText }: Props) {
  const [lang, setLang] = useState("eng");
  const [progress, setProgress] = useState<Progress | null>(null);
  const [note, setNote] = useState<{ tone: "ok" | "error"; text: string } | null>(null);
  const input = useRef<HTMLInputElement>(null);
  const send = useRef(onText);
  useEffect(() => { send.current = onText; });
  useEffect(() => () => void stopReader(), []);

  // read again when another picture or another language is picked
  useEffect(() => {
    if (!file) return;
    let live = true;
    const problem = !file.type.startsWith("image/") ? "That file is not a picture."
      : file.size > MAX_FILE_MB * 1024 * 1024 ? `The picture is larger than ${MAX_FILE_MB} MB.` : null;
    const job = problem ? Promise.reject(new Error(problem)) : readImage(file, lang, (p) => live && setProgress(p));
    job.then((r) => {
      if (!live) return;
      if (!r.text) {
        setNote({ tone: "error", text: "No readable text found. If the message is not in English, choose its language and it will be read again." });
        return;
      }
      send.current(r.text, r.sender);
      setNote({ tone: "ok", text: r.confidence < LOW_CONFIDENCE
        ? "The picture was hard to read. Correct the text above, or choose the message's language to read it again."
        : "Text copied into the box above. Check it: the reader can get letters and links wrong." });
    }).catch((e: Error) => {
      if (live) setNote({ tone: "error", text: problem ?? (/decode|source image/i.test(e.message)
        ? "This picture could not be opened. Try a PNG or JPG screenshot." : "The text reader could not start. Check your connection and try again.") });
    }).finally(() => { if (live) setProgress(null); });
    return () => { live = false; };
  }, [file, lang]);

  const busy = progress !== null;
  return (
    <div className="ocr" data-testid="screenshot">
      <div className="row">
        <button type="button" className="btn ghost" onClick={() => input.current?.click()} disabled={busy} data-testid="read-screenshot">
          <ImageUp size={15} aria-hidden /> Check a screenshot
        </button>
        <label className="field">
          <span>Language in the picture</span>
          <select className="select" value={lang} onChange={(e) => { setNote(null); setLang(e.target.value); }} data-testid="ocr-language">
            {OCR_LANGS.map((l) => <option key={l.code} value={l.code}>{l.label}</option>)}
          </select>
        </label>
        <input ref={input} type="file" accept="image/*" hidden data-testid="screenshot-input" aria-label="Screenshot"
               onChange={(e) => { setNote(null); onFile(e.target.files?.[0] ?? null); e.target.value = ""; }} />
      </div>
      <p className={`small ${note?.tone === "error" ? "error" : "muted"}`} role="status" data-testid="ocr-status">
        {busy ? (progress.step === "loading" ? "Getting the text reader ready. The first time downloads 5 to 8 MB…"
          : `Reading the picture… ${Math.round(progress.done * 100)}%`)
          : note?.text ?? "The picture stays on your device. Only the text in the box is checked."}
      </p>
    </div>
  );
}
