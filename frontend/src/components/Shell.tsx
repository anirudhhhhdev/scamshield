import { Link, NavLink, Outlet } from "react-router-dom";
import { BarChart3, Cpu, Flag, History, Link2, LogOut, MessageSquareWarning, UserCog } from "lucide-react";
import { useAuth } from "../lib/auth";
import Footer from "./Footer";
import { ShieldMark } from "./ShieldMark";

const NAV = [
  { to: "/app", label: "Check", icon: MessageSquareWarning, k: "1" },
  { to: "/app/links", label: "UPI & Links", icon: Link2, k: "2" },
  { to: "/app/reports", label: "Reports", icon: Flag, k: "3" },
  { to: "/app/history", label: "History", icon: History, k: "4" },
  { to: "/app/insights", label: "Insights", icon: BarChart3, k: "5" },
  { to: "/app/model", label: "Model", icon: Cpu, k: "6" },
  { to: "/app/account", label: "Account", icon: UserCog, k: "7" },
];

function Nav() {
  return (
    <nav className="nav" aria-label="Main">
      {NAV.map(({ to, label, icon: Icon, k }) => (
        <NavLink key={to} to={to} end={to === "/app"}>
          <Icon size={16} strokeWidth={1.75} aria-hidden />
          {label}
          <span className="k">{k}</span>
        </NavLink>
      ))}
    </nav>
  );
}

export default function Shell() {
  const { user, logout, demoRefreshing } = useAuth();
  return (
    <div className="shell">
      <aside className="side">
        <div className="brand">
          <ShieldMark />
          <span className="brand-name">ScamShield</span>
          <span className="brand-tag">IN</span>
        </div>
        <Nav />
        <div className="helpline">
          Lost money to a scam?
          <b>Call 1930</b>
          or report at <a href="https://cybercrime.gov.in" target="_blank" rel="noreferrer">cybercrime.gov.in</a>.{" "}
          <Link to="/help">What to do now</Link>
        </div>
        <div className="side-foot">
          <div className="who" title={user?.email}>{user?.name}</div>
          <div className="muted" style={{ overflow: "hidden", textOverflow: "ellipsis" }}>{user?.email}</div>
          <button className="btn ghost sm" style={{ marginTop: 8 }} onClick={logout}>
            <LogOut size={14} aria-hidden /> Sign out
          </button>
        </div>
      </aside>
      <header className="topbar">
        <div className="brand">
          <ShieldMark />
          <span className="brand-name">ScamShield</span>
          <button className="btn ghost sm" onClick={logout} aria-label="Sign out"><LogOut size={14} /></button>
        </div>
        <Nav />
      </header>
      <div style={{ minWidth: 0 }}>
        {user?.is_demo && (
          <div className="demo-banner" role="note" data-testid="demo-banner">
            <b>Demo account – resets automatically.</b> The history, reports and charts are generated sample data,
            not real activity. Anything you add is wiped at the next reset and never counts for real users.
            {demoRefreshing && <span data-testid="demo-refreshing"> Fresh sample data is being generated – reload in a few seconds.</span>}
          </div>
        )}
        <main className="main">
          <Outlet />
        </main>
        <Footer />
      </div>
    </div>
  );
}
