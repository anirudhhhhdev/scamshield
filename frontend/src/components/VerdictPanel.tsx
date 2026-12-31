import { Link } from "react-router-dom";
import { Ban, Check, KeyRound, Phone, Send, X } from "lucide-react";
import { SAFE_CATEGORIES, type Analysis, type ConfidenceLevel, type Flag, type Verdict } from "../lib/types";
import { KIND_LABEL, pct } from "../lib/format";
import { DISCLAIMER, UNSURE_LABEL, VERDICT_LABEL, hitFlags, reasonLine, shareText } from "../lib/verdict";

type Band = Verdict | "Unsure";

export function ScoreMeter({ score, verdict, cutoffs, unsureFrom }: { score: number; verdict: Band; cutoffs: [number, number]; unsureFrom?: number | null }) {
  const [s, c] = cutoffs;
  const u = unsureFrom ?? s;
  const track = `linear-gradient(to right, var(--safe-tint) 0 ${u}%, var(--rule) ${u}% ${s}%, var(--sus-tint) ${s}% ${c}%, var(--scam-tint) ${c}% 100%)`;
  return (
    <div className="meter" role="meter" aria-valuemin={0} aria-valuemax={100} aria-valuenow={score} aria-label="Risk score">
      <div className="meter-track" style={{ background: track }} />
      <div className={`meter-fill ${verdict}`} style={{ width: `${score}%` }} />
      {cutoffs.map((t) => (
        <span key={t}>
          <span className="meter-tick" style={{ left: `${t}%` }} />
          <span className="meter-scale" style={{ left: `${t}%`, top: 14 }}>{t}</span>
        </span>
      ))}
    </div>
  );
}

export function FlagList({ flags }: { flags: Flag[] }) {
  const sorted = [...flags].sort((a, b) => Number(b.hit) - Number(a.hit) || b.weight - a.weight);
  return (
    <ul className="flags" aria-label="Red flag checklist">
      {sorted.map((f) => (
        <li key={f.id} className={f.hit ? "hit" : "off"} data-flag={f.id} data-hit={f.hit}>
          <span className="ico">{f.hit ? <X size={15} strokeWidth={2.5} aria-label="found" /> : <Check size={15} aria-label="not found" />}</span>
          <span>
            {f.label}
            {f.id === "non_official_sender" && f.checked === false && <span className="muted small"> — add a sender to check</span>}
          </span>
          <span className="w">{f.hit ? `+${f.weight.toFixed(2)}` : ""}</span>
          {f.hit && f.details && f.details.length > 0 && (
            <span className="det">{f.details.map((d) => <div key={d}>{d}</div>)}</span>
          )}
        </li>
      ))}
    </ul>
  );
}

const LEVELS: Record<ConfidenceLevel, { n: number; text: string }> = {
  high: { n: 3, text: "high" },
  medium: { n: 2, text: "medium — rules or reports overrode the model" },
  low: { n: 1, text: "low" },
};

export function Confidence({ level, language }: { level: ConfidenceLevel; language?: string | null }) {
  const l = language && level === "medium" ? { n: 2, text: "medium — word lists only" } : LEVELS[level];
  return (
    <span className="conf" data-testid="confidence">
      <span className="conf-dots" aria-hidden>{[1, 2, 3].map((i) => <i key={i} className={i <= l.n ? "on" : ""} />)}</span>
      {l.text}
    </span>
  );
}

export function ShareWarning({ a, message }: { a: Analysis; message?: string }) {
  async function share() {
    const text = shareText(a, message);
    if (navigator.share) {
      try { await navigator.share({ text }); return; } catch (e) { if ((e as Error).name === "AbortError") return; }
    }
    window.open(`https://wa.me/?text=${encodeURIComponent(text)}`, "_blank", "noopener");
  }
  return (
    <button type="button" className="btn ghost sm" onClick={share} data-testid="share-warning">
      <Send size={14} aria-hidden /> Send this warning to family
    </button>
  );
}

/** Why the message was judged this way: the red flags found and the words the model reacted to. */
export function Why({ a }: { a: Analysis }) {
  const hits = hitFlags(a).slice(0, 5);
  const words = a.spans.filter((s) => s.source === "model").sort((x, y) => (y.weight ?? 0) - (x.weight ?? 0)).slice(0, 5);
  if (!hits.length && !words.length) return null;
  return (
    <div className="why" data-testid="why">
      <h2>What we noticed</h2>
      {hits.length > 0 && <ul>{hits.map((f) => <li key={f.id}>{f.label}</li>)}</ul>}
      {words.length > 0 && (
        <p className="small">
          Words that raised the score: {words.map((w, i) => <span key={w.start}>{i > 0 && ", "}<q>{w.text}</q></span>)}
        </p>
      )}
      <p className="small muted">These are warning signs, not proof of fraud.</p>
    </div>
  );
}

/** Simple view (B13): big verdict, one-line reason, what we noticed, three actions. */
export function SimpleVerdict({ a, message }: { a: Analysis; message?: string }) {
  const unsure = a.status === "insufficient_confidence";
  const band: Band = unsure ? "Unsure" : a.verdict;
  const safe = band === "Safe";
  return (
    <div className={`simple ${band}`} data-testid="simple-verdict">
      <div className={`verdict-word big ${band}`} data-testid="verdict">{unsure ? UNSURE_LABEL : VERDICT_LABEL[a.verdict]}</div>
      <p className="reason" data-testid="reason">{reasonLine(a)}</p>
      {/* no sign found by the word lists would show as 0, which looks like "safe" */}
      {!(unsure && a.language) && <p className="small muted">Risk score <b className="mono">{a.score}</b> out of 100</p>}
      <Why a={a} />
      {safe ? (
        <p className="small tip">{a.advice[0] ?? "Looks normal."} Still, never share an OTP or PIN with anyone.</p>
      ) : (
        <ul className="actions" aria-label="What to do now">
          <li><Ban size={16} aria-hidden /> Don't click any link in it.</li>
          <li><KeyRound size={16} aria-hidden /> Don't share any OTP, PIN or password. No bank or app ever asks.</li>
          <li><Phone size={16} aria-hidden /> Lost money? Call <a href="tel:1930" className="mono">1930</a> right away.{" "}
            <Link to="/help" state={{ message }} data-testid="get-help">Get help</Link></li>
        </ul>
      )}
      {!safe && <ShareWarning a={a} message={message} />}
      <p className="small muted" data-testid="disclaimer">{DISCLAIMER}</p>
    </div>
  );
}

export default function VerdictPanel({ a, pending, message }: { a: Analysis; pending?: boolean; message?: string }) {
  const comp = a.components;
  const unsure = a.status === "insufficient_confidence";
  const band: Band = unsure ? "Unsure" : a.verdict;
  // cut-offs always come from the API (they are chosen on validation data for each model version)
  const cutoffs: [number, number] = [a.thresholds.suspicious, a.thresholds.scam];
  return (
    <div className={`panel ${pending ? "pending" : ""}`} data-testid="verdict-panel" aria-live="polite">
      <SimpleVerdict a={a} message={message} />
      <details className="tech" data-testid="tech-details">
        <summary>Technical details</summary>
      <div className="verdict-top">
        <div>
          <div className="muted small">Risk score</div>
          <div className="small muted">{unsure ? "Not decided" : VERDICT_LABEL[a.verdict]}</div>
        </div>
        <div className="score" data-testid="score">{a.score}<small>/100</small></div>
        <ScoreMeter score={a.score} verdict={band} cutoffs={cutoffs} unsureFrom={a.thresholds.uncertain_from} />
      </div>
      {unsure && (
        <div className="abstain" data-testid="abstain">
          <strong>Why we can't tell</strong>
          <ul>{a.abstain_reasons.map((r) => <li key={r.id} data-reason={r.id}>{r.text}</li>)}</ul>
        </div>
      )}
      <dl className="meta-grid">
        <dt>Confidence</dt>
        <dd><Confidence level={a.confidence_level} language={a.language} /></dd>
        <dt>Model</dt>
        {a.language ? (
          <dd className="small" data-testid="native-note">Not used. The model only knows English and Hinglish, so word lists for {a.language} decided.
            Native speakers have not checked these lists yet.</dd>
        ) : <dd className="small">
          <span className="mono">{pct(a.scam_probability, 1)}</span> from the wording alone
          <span className="muted"> · calibrated as if scams and normal messages were equally common, so it is not the real chance of fraud</span>
        </dd>}
        <dt>Pattern</dt>
        {a.language ? <dd data-testid="category"><strong>{SAFE_CATEGORIES.includes(a.category) ? "—" : a.category_label}</strong></dd> : <>
          <dd data-testid="category"><strong>{a.category_label}</strong> <span className="muted mono small">{pct(a.category_confidence)}</span>
            <span className="muted small"> · trained on synthetic examples</span></dd>
          <dt>Also close</dt>
          <dd className="small">
            {a.top_categories.filter((c) => c.category !== a.category).slice(0, 2)
              .map((c) => `${c.label} ${pct(c.p)}`).join(" · ") || "—"}
          </dd>
        </>}
        <dt>Signals</dt>
        <dd>
          <div className="bars">
            <span>Model</span><div className="bar"><span style={{ width: pct(comp.model) }} /></div><span className="mono">{comp.model.toFixed(2)}</span>
            <span>Rules</span><div className="bar"><span style={{ width: pct(comp.rules) }} /></div><span className="mono">{comp.rules.toFixed(2)}</span>
            <span>Community</span><div className="bar"><span style={{ width: pct(comp.community) }} /></div><span className="mono">{comp.community.toFixed(2)}</span>
          </div>
        </dd>
      </dl>
      {a.identifiers.length > 0 && (
        <div style={{ borderTop: "1px solid var(--rule)" }}>
          <div className="panel-h" style={{ borderBottom: 0, paddingBottom: 0 }}><h2>Found in message</h2></div>
          <div className="table-wrap" tabIndex={0} role="region" aria-label="Table (scroll sideways on small screens)">
            <table className="t">
              <tbody>
                {a.identifiers.map((i) => (
                  <tr key={i.kind + i.value}>
                    <td className="muted">{KIND_LABEL[i.kind]}</td>
                    <td className="mono" style={{ overflowWrap: "anywhere" }}>{i.raw}</td>
                    <td>
                      {i.reports > 0
                        ? <span className="tag medium" data-testid="reported-tag">{i.reports} report{i.reports > 1 ? "s" : ""}</span>
                        : <span className={`tag ${i.risk}`}>{i.risk}</span>}
                    </td>
                    <td className="n">
                      {i.kind !== "upi_link" && i.kind !== "email" && (
                        <Link to={`/app/reports?kind=${i.kind}&value=${encodeURIComponent(i.value)}`} className="small">Report</Link>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
      <div className="panel-h" style={{ borderTop: "1px solid var(--rule)" }}>
        <h2>Red flags</h2>
        <span className="right mono small muted">{a.flags.filter((f) => f.hit).length} of {a.flags.length}</span>
      </div>
      <FlagList flags={a.flags} />
      <div className="advice">
        <h2>Advice</h2>
        <ol>
          {a.advice.map((t) => <li key={t}>{linkify(t)}</li>)}
        </ol>
      </div>
      </details>
    </div>
  );
}

function linkify(t: string) {
  const parts = t.split(/(cybercrime\.gov\.in|1930)/);
  return parts.map((p, i) =>
    p === "cybercrime.gov.in" ? <a key={i} href="https://cybercrime.gov.in" target="_blank" rel="noreferrer">{p}</a>
      : p === "1930" ? <a key={i} href="tel:1930" className="mono">1930</a>
      : p,
  );
}
