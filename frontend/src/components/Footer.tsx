import { Link } from "react-router-dom";

export const REPO = "https://github.com/anirudhhhhdev/scamshield";

export default function Footer() {
  return (
    <footer className="site-foot">
      <span>ScamShield is a student project, not a bank or government service.</span>
      <nav aria-label="Footer">
        <Link to="/#how-it-works">How it works</Link>
        <Link to="/help">I've been scammed</Link>
        <Link to="/#stay-safe">Stay safe</Link>
        <Link to="/model">Model card</Link>
        <Link to="/privacy">Privacy</Link>
        <a href={REPO} target="_blank" rel="noreferrer">Source code</a>
        <a href="https://cybercrime.gov.in" target="_blank" rel="noreferrer">Report a cyber crime (1930)</a>
      </nav>
    </footer>
  );
}
