import { useEffect } from "react";
import { Link, useLocation, useSearchParams } from "react-router-dom";
import { AtSign, Brain, Camera, Languages, LifeBuoy, EyeOff, Flag, Highlighter, Link2, ListChecks, MessageSquareWarning, ShieldAlert, Smartphone } from "lucide-react";
import { ShieldMark } from "../components/ShieldMark";
import Analyzer from "../components/Analyzer";
import DemoButton from "../components/DemoButton";
import Footer, { REPO } from "../components/Footer";
import { useAuth } from "../lib/auth";
import { DISCLAIMER } from "../lib/verdict";

const STEPS = [
  { icon: ListChecks, title: "Rules", text: "Hand-written checks for things scammers do: asking for an OTP or PIN, a UPI collect request, threats, fake urgency, look-alike links and unknown UPI handles." },
  { icon: Brain, title: "A small ML model", text: "For English and Hinglish, it compares the wording with thousands of real scam messages reported by the public, everyday messages and Indian examples written for this project. It also guesses the scam type." },
  { icon: Flag, title: "Community reports", text: "Numbers, UPI IDs and links reported by at least 3 different accounts older than a day add to the score. Reports are unverified." },
  { icon: ShieldAlert, title: "Safety floor and “uncertain”", text: "A message that asks for an OTP/PIN or threatens to leak photos is never shown as likely legitimate. When the signs are mixed, the answer is “Uncertain”, not a guess." },
];

const FEATURES = [
  { icon: MessageSquareWarning, title: "SMS, WhatsApp and e-mail", text: "Paste any message in English or Hinglish and get a clear answer in seconds." },
  { icon: Camera, title: "Check a screenshot", text: "Choose a picture of a message. The words are read on your own device, so the picture is never uploaded." },
  { icon: Languages, title: "Indian languages", text: "Looks for scam signs in Hindi, Bengali, Marathi, Telugu, Tamil, Gujarati, Urdu, Kannada, Odia, Malayalam and Punjabi. These checks are basic, so it never calls such a message safe." },
  { icon: LifeBuoy, title: "Help after a scam", text: "What to do in the first hour, and a complaint text ready to copy for cybercrime.gov.in." },
  { icon: Highlighter, title: "Reasons, not just a score", text: "See the warning signs and the words that raised the score, then what to do next." },
  { icon: Link2, title: "Link and UPI checks", text: "Finds look-alike websites, short links, fake UPI handles and risky payment requests." },
  { icon: AtSign, title: "E-mail address checks", text: "Warns when a “bank” writes from a free address or a look-alike domain." },
  { icon: EyeOff, title: "Private by default", text: "Messages are not saved unless you sign in and press Save. OTPs are masked before saving." },
  { icon: Smartphone, title: "Works on your phone", text: "Add it to your home screen and share a message to it straight from another app." },
];

const SAFETY = [
  "Never share an OTP, PIN, CVV or password. No bank, app or police officer needs it.",
  "You never enter your UPI PIN to receive money. A PIN always sends money.",
  "Don't open links in unexpected messages. Open the official app or type the address yourself.",
  "Call the number printed on your card, not the one in the message.",
  "Nobody can arrest you over a video call. “Digital arrest” is always a scam.",
  "Pressure to act right now is itself a warning sign. Stop and ask someone you trust.",
];

export default function Landing() {
  const { user } = useAuth();
  const [params] = useSearchParams();
  const { hash } = useLocation();
  // the router does not scroll to "#stay-safe" by itself
  useEffect(() => { if (hash) document.getElementById(hash.slice(1))?.scrollIntoView(); }, [hash]);
  const shared = [params.get("text"), params.get("url")].filter(Boolean).join(" ").slice(0, 2000);
  return (
    <div className="landing">
      <header className="land-top">
        <Link to="/" className="brand">
          <ShieldMark />
          <span className="brand-name">ScamShield</span>
          <span className="brand-tag">IN</span>
        </Link>
        <nav className="land-nav" aria-label="Account">
          {user ? <Link className="btn sm" to="/app">Open app</Link> : (
            <>
              <Link className="btn ghost sm" to="/login">Sign in</Link>
              <Link className="btn sm" to="/login?mode=register" data-testid="signup">Sign up</Link>
            </>
          )}
        </nav>
      </header>

      <main className="main land-main">
        <section className="hero">
          <h1>Got a strange SMS, WhatsApp message or e-mail? Paste it here before you click, pay or share a code.</h1>
          <p className="muted">Free, no sign-up needed. Messages checked here are not saved.</p>
          <p><b>Already paid or shared a code?</b> <Link to="/help" data-testid="help-link">See what to do right now</Link></p>
          <div className="hero-actions">
            {!user && <DemoButton />}
            {!user && <Link className="linkbtn" to="/login?mode=register">Create an account for history and reports</Link>}
          </div>
        </section>

        <Analyzer guest={!user} initialText={shared} autoFocus={!shared} />

        <section className="land-shot section" aria-label="Screenshot">
          <h2>What you get</h2>
          <picture>
            <source media="(max-width: 600px)" srcSet="/screenshots/check-mobile.png" />
            <img src="/screenshots/check-desktop.png" width={1280} height={800} loading="lazy"
                 alt="ScamShield result for a fake KYC message: verdict Scam, the reason, three things to do, and highlighted risky words." />
          </picture>
        </section>

        <section id="features" className="section how" data-testid="features">
          <h2>Key features</h2>
          <ul className="steps">
            {FEATURES.map(({ icon: Icon, title, text }) => (
              <li key={title}><Icon size={20} aria-hidden /><div><b>{title}</b><p className="small">{text}</p></div></li>
            ))}
          </ul>
        </section>

        <section id="how-it-works" className="section how">
          <h2>How it works</h2>
          <ol className="steps">
            {STEPS.map(({ icon: Icon, title, text }) => (
              <li key={title}>
                <Icon size={20} aria-hidden />
                <div><b>{title}</b><p className="small">{text}</p></div>
              </li>
            ))}
          </ol>
          <p className="small">
            {DISCLAIMER} It is a student project and it makes mistakes. Read the{" "}
            <a href={`${REPO}/blob/main/docs/HOW_IT_WORKS.md#known-weaknesses`} target="_blank" rel="noreferrer">known limitations</a>,
            the <Link to="/model">model card</Link> and how it was tested before trusting a result. If you already lost money,
            call <a href="tel:1930" className="mono">1930</a> now.
          </p>
        </section>

        <section id="stay-safe" className="section" data-testid="safety-info">
          <h2>Stay safe</h2>
          <ul className="safety">{SAFETY.map((t) => <li key={t}>{t}</li>)}</ul>
          <p>
            <b>Already lost money or shared a code?</b> Call <a href="tel:1930" className="mono">1930</a> right away, tell your
            bank to block the account, and report it at{" "}
            <a href="https://cybercrime.gov.in" target="_blank" rel="noreferrer">cybercrime.gov.in</a>.{" "}
            <Link to="/help">See the steps for your case</Link>.
          </p>
        </section>
      </main>
      <Footer />
    </div>
  );
}
