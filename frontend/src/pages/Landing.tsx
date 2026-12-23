import { Link, useSearchParams } from "react-router-dom";
import { Flag, ListChecks, Brain, ShieldAlert } from "lucide-react";
import { ShieldMark } from "../components/ShieldMark";
import Analyzer from "../components/Analyzer";
import DemoButton from "../components/DemoButton";
import Footer, { REPO } from "../components/Footer";
import { useAuth } from "../lib/auth";

const STEPS = [
  { icon: ListChecks, title: "Rules", text: "Hand-written checks for things scammers do: asking for an OTP or PIN, a UPI collect request, threats, fake urgency, look-alike links and unknown UPI handles." },
  { icon: Brain, title: "A small ML model", text: "A TF-IDF + logistic regression model trained on public SMS spam data and on synthetic Indian scam templates (labelled as synthetic). It also guesses the scam type." },
  { icon: Flag, title: "Community reports", text: "Numbers, UPI IDs and links reported by at least 3 different accounts older than a day add to the score. Reports are unverified." },
  { icon: ShieldAlert, title: "Safety floor and “can't tell”", text: "A message that asks for an OTP/PIN or threatens you is never shown as Safe. When the model is unsure and nothing backs either way, it says so instead of guessing." },
];

export default function Landing() {
  const { user } = useAuth();
  const [params] = useSearchParams();
  const shared = [params.get("text"), params.get("url")].filter(Boolean).join(" ").slice(0, 2000);
  return (
    <div className="landing">
      <header className="land-top">
        <Link to="/" className="brand" aria-label="ScamShield home">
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
          <h1>Got a strange SMS or WhatsApp message? Paste it here before you click, pay or share a code.</h1>
          <p className="muted">Free, no sign-up needed. Messages checked here are not saved.</p>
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
            It is a student project and it makes mistakes. Read the{" "}
            <a href={`${REPO}/blob/main/docs/HOW_IT_WORKS.md#known-weaknesses`} target="_blank" rel="noreferrer">known limitations</a>,
            the <Link to="/model">model card</Link> and how it was tested before trusting a result. If you already lost money,
            call <a href="tel:1930" className="mono">1930</a> now.
          </p>
        </section>
      </main>
      <Footer />
    </div>
  );
}
