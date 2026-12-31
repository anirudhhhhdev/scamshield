import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { ClipboardPaste, Save, Search } from "lucide-react";
import { api } from "../lib/api";
import { useToast } from "../lib/toast";
import type { Analysis, CheckItem, ModelInfo } from "../lib/types";
import ScreenshotReader from "./ScreenshotReader";
import Highlight, { HighlightLegend } from "./Highlight";
import VerdictPanel from "./VerdictPanel";
import { VERDICT_LABEL } from "../lib/verdict";
import { DEBOUNCE_MS, MIN_LIVE_CHARS, SAMPLES } from "../lib/samples";

type Props = { guest?: boolean; initialText?: string; autoFocus?: boolean };

export default function Analyzer({ guest = false, initialText = "", autoFocus = false }: Props) {
  const [text, setText] = useState(initialText);
  const [sender, setSender] = useState("");
  const [result, setResult] = useState<{ key: string; text: string; a: Analysis } | null>(null);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState<{ key: string; msg: string } | null>(null);
  const [saving, setSaving] = useState(false);
  const [picture, setPicture] = useState<File | null>(null);
  const [model, setModel] = useState<ModelInfo | null>(null);
  const toast = useToast();
  const seq = useRef(0);
  const ctrl = useRef<AbortController | null>(null);
  const key = `${text}\u0000${sender}`;

  useEffect(() => {
    api<ModelInfo>("/api/model").then(setModel).catch(() => setModel(null));
  }, []);

  function run(body: string, from: string) {
    ctrl.current?.abort();
    const c = new AbortController();
    ctrl.current = c;
    const id = ++seq.current;
    const k = `${body}\u0000${from}`;
    setRunning(true);
    api<Analysis>("/api/check/analyze", { method: "POST", json: { text: body, sender: from || null }, signal: c.signal })
      .then((r) => { if (id === seq.current) { setResult({ key: k, text: body, a: r }); setError(null); } })
      .catch((e) => { if (id === seq.current && e.name !== "AbortError") setError({ key: k, msg: e.message }); })
      .finally(() => { if (id === seq.current) setRunning(false); });
  }

  // live analysis: only after a pause in typing and only for messages long enough to judge;
  // every state change happens in the timer callback, not in the effect body
  useEffect(() => {
    if (text.trim().length < MIN_LIVE_CHARS) return;
    const t = setTimeout(() => run(text, sender), DEBOUNCE_MS);
    return () => clearTimeout(t);
  }, [text, sender]);

  function checkNow(e?: React.FormEvent) {
    e?.preventDefault();
    if (text.trim()) run(text, sender);
  }

  async function paste() {
    try {
      const t = await navigator.clipboard.readText();
      if (t) setText(t.slice(0, 2000));
      else toast("The clipboard is empty.", { tone: "error" });
    } catch {
      toast("Your browser did not allow reading the clipboard. Long-press in the box and choose Paste.", { tone: "error" });
    }
  }

  async function save() {
    if (!text.trim()) return;
    setSaving(true);
    try {
      const item = await api<CheckItem>("/api/checks", { method: "POST", json: { text, sender: sender || null } });
      const label = item.status === "insufficient_confidence" ? "Not decided" : VERDICT_LABEL[item.verdict];
      toast(`Saved (${label}, score ${item.score}). Numbers like OTPs were masked.`, { action: <Link to="/app/history">View history</Link> });
      if (item.result) setResult({ key, text, a: item.result });
    } catch (err) {
      toast((err as Error).message, { tone: "error" });
    } finally {
      setSaving(false);
    }
  }

  const shown = result && text.trim() ? result : null;
  const stale = shown !== null && shown.key !== key;
  const err = error && error.key === key ? error.msg : null;
  const ops = model?.card?.operating_points;

  return (
    <div className="check-grid">
      <div>
        <form className="panel" onSubmit={checkNow}>
          <div className="panel-h">
            <h2>Message</h2>
            <span className="right counter">{text.length}/2000</span>
          </div>
          <div className="panel-b" style={{ display: "grid", gap: 12 }}>
            <label className="field">
              <span className="sr-only">Message text</span>
              <textarea
                className="textarea"
                data-testid="message-input"
                value={text}
                maxLength={2000}
                placeholder="Paste the SMS, WhatsApp message or e-mail here"
                onChange={(e) => setText(e.target.value)}
                onPaste={(e) => {
                  const img = [...e.clipboardData.files].find((f) => f.type.startsWith("image/"));
                  if (img) { e.preventDefault(); setPicture(img); }
                }}
                autoFocus={autoFocus}
              />
            </label>
            <div className="row">
              <label className="field grow">
                <span>Sender (optional)</span>
                <input className="input mono" data-testid="sender-input" value={sender} maxLength={40}
                       placeholder="VM-HDFCBK or +91 98xxx xxxxx" onChange={(e) => setSender(e.target.value)} />
              </label>
            </div>
            <div className="row" style={{ flexWrap: "wrap" }}>
              <button className="btn" type="submit" disabled={!text.trim() || running} data-testid="check-now">
                <Search size={15} aria-hidden /> {running ? "Checking…" : "Check"}
              </button>
              <button className="btn ghost" type="button" onClick={paste} data-testid="paste">
                <ClipboardPaste size={15} aria-hidden /> Paste
              </button>
              {!guest && (
                <button className="btn ghost" type="button" onClick={save} disabled={!text.trim() || saving} data-testid="save-check">
                  <Save size={15} aria-hidden /> {saving ? "Saving…" : "Save to history"}
                </button>
              )}
            </div>
            <ScreenshotReader file={picture} onFile={setPicture} onText={(t, from) => { setText(t); setSender(from ?? ""); }} />
            <div className="samples">
              <span className="muted small">Try:</span>
              {SAMPLES.map((s) => (
                <button type="button" className="chip" key={s.label}
                        onClick={() => { setText(s.text); setSender(s.sender ?? ""); }}>
                  {s.label}
                </button>
              ))}
              {text && <button type="button" className="linkbtn small" onClick={() => { setText(""); setSender(""); }}>Clear</button>}
            </div>
          </div>
        </form>

        {shown && (
          <div className="panel section">
            <div className="panel-h">
              <h2>What drove the result</h2>
              <span className="right small muted">{running ? "checking…" : `${shown.a.spans.length} highlighted`}</span>
            </div>
            <div className="preview" data-testid="preview"><Highlight text={shown.text} spans={shown.a.spans} /></div>
            <HighlightLegend />
          </div>
        )}
        {err && <p className="error section" role="alert">{err}</p>}
      </div>

      <div>
        {shown ? (
          <VerdictPanel a={shown.a} pending={running || stale} message={shown.text} />
        ) : (
          <div className="panel placeholder" data-testid="placeholder">
            <p style={{ marginTop: 0 }}>
              {running ? "Checking…" : `Paste a message and press Check. Results also appear by themselves after you stop typing (messages of ${MIN_LIVE_CHARS}+ characters).`}
            </p>
            {ops ? (
              <p className="small" style={{ marginTop: 12 }} data-testid="cutoffs">
                Each message gets a 0–100 risk score. Under {ops.uncertain_score ?? ops.suspicious_score} is{" "}
                <b style={{ color: "var(--safe)" }}>{VERDICT_LABEL.Safe.toLowerCase()}</b>
                {ops.uncertain_score !== undefined && ops.uncertain_score < ops.suspicious_score &&
                  <>, {ops.uncertain_score}–{ops.suspicious_score - 1} <b>uncertain</b></>}
                , {ops.suspicious_score}{ops.scam_score > ops.suspicious_score + 1 && <>–{ops.scam_score - 1}</>}{" "}
                <b style={{ color: "var(--sus)" }}>{VERDICT_LABEL.Suspicious.toLowerCase()}</b>, {ops.scam_score} and
                above <b style={{ color: "var(--scam)" }}>{VERDICT_LABEL.Scam.toLowerCase()}</b>. These cut-offs were chosen on validation
                data (model v{model?.card?.model_version}, <Link to={guest ? "/model" : "/app/model"}>details</Link>).
              </p>
            ) : model && !model.available ? (
              <p className="error" style={{ marginTop: 12 }}>The model is not available right now, so messages cannot be checked. UPI and link checks still work.</p>
            ) : null}
            <p className="small" style={{ marginTop: 12 }} data-testid="safety-floor">
              <b>Safety floor:</b> a message is never shown as likely legitimate if it asks for an OTP, PIN or password, asks you
              to approve a UPI collect request or install an app, threatens to leak photos, or announces a prize,
              even when its score is low. It is shown as at least “{VERDICT_LABEL.Suspicious}”.
            </p>
            {ops?.uncertain_band && (
              <p className="small muted" style={{ marginTop: 12 }}>
                When the signs are mixed you'll see “Uncertain”, not a guess.
              </p>
            )}
            <p className="small muted" style={{ marginTop: 12 }}>
              {guest
                ? "Nothing you paste here is saved. Sign in only if you want a history or to report numbers."
                : "Nothing is stored until you press “Save to history”. Saved messages have OTPs and account numbers masked and are deleted after 90 days."}
            </p>
          </div>
        )}
      </div>
    </div>
  );
}
