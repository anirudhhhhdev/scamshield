import { useState } from "react";
import { useLocation } from "react-router-dom";
import { Copy, ExternalLink, Phone } from "lucide-react";
import PublicLayout from "../components/PublicLayout";
import { useToast } from "../lib/toast";
import { type Complaint, complaintText, EMPTY, PAID_BY } from "../lib/complaint";

const PORTAL = "https://cybercrime.gov.in";
const TOLD_BANK = "Call your bank on the number printed on your card or passbook. Ask it to block the account, card or UPI, and note the complaint number it gives you.";
const FILE = "File the full complaint at cybercrime.gov.in the same day. You can prepare the text below.";

const CASES: { id: string; label: string; steps: string[] }[] = [
  { id: "money", label: "I sent money", steps: [
    "Call 1930 now. The sooner the banks know, the better the chance that the money can still be held.",
    "Have ready: the amount, the time, your bank's name and the 12-digit UPI or bank transaction ID (in your payment app, open the payment).",
    TOLD_BANK, FILE,
  ] },
  { id: "secret", label: "I shared an OTP, PIN or card details", steps: [
    TOLD_BANK,
    "Change your UPI PIN, net banking password and e-mail password, on your own phone and in the official app.",
    "Look at your recent payments. If any money is gone, call 1930 at once.",
    "If you shared a WhatsApp code, register your number in WhatsApp again and turn on two-step verification.",
  ] },
  { id: "app", label: "I installed an app they sent", steps: [
    "Switch on flight mode, so nobody can control the phone from outside.",
    "From another phone, call your bank and ask it to block net banking and UPI.",
    "Uninstall the app they sent and any screen-sharing app. If it will not go away, back up your photos and reset the phone.",
    "Change your passwords and UPI PIN from a different, clean device. If money is gone, call 1930.",
  ] },
  { id: "threat", label: "They are threatening me", steps: [
    "Hang up. No police officer, court or agency arrests anyone or takes money over a video call.",
    "Do not pay, even if they threaten to send photos to your contacts. People who pay are usually asked again.",
    "Take screenshots of the profile, number and messages, then block them. Set your social media accounts to private.",
    "Tell somebody you trust, and report it at cybercrime.gov.in or call 1930. In danger, call 112. Under 18, you can also call Childline on 1098.",
  ] },
  { id: "nothing", label: "I only got the message", steps: [
    "Nothing is lost. Do not reply, do not open the link and do not call the number in it.",
    "Block the sender and report the message as spam in your messages app or WhatsApp.",
    "You can also report the number at sancharsaathi.gov.in (Chakshu), the government's page for suspected fraud calls and messages.",
  ] },
];

const LINKS = /(cybercrime\.gov\.in|sancharsaathi\.gov\.in|\b(?:1930|1098|112)\b)/;
function withLinks(t: string) {
  return t.split(LINKS).map((p, i) => i % 2 === 0 ? p
    : /^\d+$/.test(p) ? <a key={i} href={`tel:${p}`} className="mono">{p}</a>
      : <a key={i} href={`https://${p}`} target="_blank" rel="noreferrer">{p}</a>);
}

function Builder({ message }: { message?: string }) {
  const [c, setC] = useState<Complaint>({ ...EMPTY, story: message ? `I received this message: "${message.slice(0, 1000)}"\n` : "" });
  const toast = useToast();
  const text = complaintText(c);
  const set = (k: keyof Complaint) => (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>) =>
    setC((old) => ({ ...old, [k]: e.target.value }));
  async function copy() {
    try {
      await navigator.clipboard.writeText(text);
      toast("Copied. Paste it into the complaint form.");
    } catch {
      toast("Your browser did not allow copying. Select the text and copy it yourself.", { tone: "error" });
    }
  }
  const field = (k: keyof Complaint, label: string, props: React.InputHTMLAttributes<HTMLInputElement> = {}) => (
    <label className="field grow"><span>{label}</span>
      <input className="input" value={c[k]} onChange={set(k)} maxLength={200} autoComplete="off" data-testid={`complaint-${k}`} {...props} /></label>
  );
  return (
    <section className="section" id="complaint">
      <h2>Prepare your complaint</h2>
      <p className="muted small">Fill in what you know. The text is written on this device: nothing you type here is sent or saved.
        Do not write your PIN, OTP, password, full card number or Aadhaar number.</p>
      <div className="help-grid">
        <div className="panel panel-b help-form">
          <div className="row">
            {field("when", "When did it happen?", { type: "datetime-local" })}
            <label className="field grow"><span>How was the money paid?</span>
              <select className="select" value={c.paidBy} onChange={set("paidBy")} data-testid="complaint-paidBy">
                <option value="">Choose</option>{PAID_BY.map((p) => <option key={p}>{p}</option>)}
              </select></label>
          </div>
          <div className="row">
            {field("amount", "Amount lost (Rs)", { inputMode: "decimal", maxLength: 20 })}
            {field("bank", "Your bank, card or wallet", { placeholder: "State Bank of India" })}
          </div>
          {field("txn", "Transaction ID or UTR (12 digits for UPI)")}
          {field("scammer", "Their phone number, UPI ID, account or link")}
          <label className="field"><span>What happened, in your own words</span>
            <textarea className="textarea" value={c.story} onChange={set("story")} maxLength={3000} data-testid="complaint-story" /></label>
        </div>
        <div className="panel">
          <div className="panel-h"><h2>Your complaint</h2></div>
          <pre className="complaint" data-testid="complaint-text" tabIndex={0} aria-label="Complaint text">{text}</pre>
          <div className="panel-b row">
            <button type="button" className="btn" onClick={copy} data-testid="copy-complaint"><Copy size={15} aria-hidden /> Copy</button>
            <a className="btn ghost" href={PORTAL} target="_blank" rel="noreferrer"><ExternalLink size={15} aria-hidden /> Open cybercrime.gov.in</a>
          </div>
        </div>
      </div>
    </section>
  );
}

export default function Help() {
  const [open, setOpen] = useState("money");
  const message = (useLocation().state as { message?: string } | null)?.message;
  const chosen = CASES.find((c) => c.id === open)!;
  return (
    <PublicLayout>
      <div data-testid="help">
        <h1>I've been scammed. What do I do now?</h1>
        <p>It happens to careful people too. Act quickly: the first hour matters most.</p>
        <div className="help-call">
          <a className="btn" href="tel:1930" data-testid="call-1930"><Phone size={16} aria-hidden /> Call 1930</a>
          <a className="btn ghost" href={PORTAL} target="_blank" rel="noreferrer"><ExternalLink size={15} aria-hidden /> cybercrime.gov.in</a>
          <span className="small muted">1930 is the national cyber fraud helpline. ScamShield is not connected to it.</span>
        </div>

        <h2 id="what-happened">What happened?</h2>
        <div className="help-cases" role="group" aria-labelledby="what-happened">
          {CASES.map((c) => (
            <button key={c.id} type="button" className={`btn ghost sm ${c.id === open ? "on" : ""}`} aria-pressed={c.id === open}
                    onClick={() => setOpen(c.id)} data-testid={`case-${c.id}`}>{c.label}</button>
          ))}
        </div>
        <ol className="help-steps" data-testid="help-steps" aria-live="polite">{chosen.steps.map((s) => <li key={s}>{withLinks(s)}</li>)}</ol>

        <section className="section">
          <h2>For everyone</h2>
          <ul className="safety">
            <li>Do not delete anything. Keep the messages, call list, screenshots, payment receipts and bank statement.</li>
            <li>Beware of a second scam: nobody can get your money back for a fee. Police, banks and 1930 do not charge.</li>
            <li>Tell the bank in writing as well, by e-mail or in its app. RBI rules protect customers who report quickly; ask the bank which time limits apply to you.</li>
          </ul>
        </section>

        <Builder message={message} />
      </div>
    </PublicLayout>
  );
}
