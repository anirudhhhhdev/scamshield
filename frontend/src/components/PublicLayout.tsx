import type { ReactNode } from "react";
import { Link } from "react-router-dom";
import { ShieldMark } from "./ShieldMark";
import Footer from "./Footer";

export default function PublicLayout({ children, className = "" }: { children: ReactNode; className?: string }) {
  return (
    <div className="landing">
      <header className="land-top">
        <Link to="/" className="brand" aria-label="ScamShield home"><ShieldMark /><span className="brand-name">ScamShield</span></Link>
        <nav className="land-nav" aria-label="Main"><Link className="btn ghost sm" to="/">Check a message</Link></nav>
      </header>
      <main className={`main ${className}`}>{children}</main>
      <Footer />
    </div>
  );
}
