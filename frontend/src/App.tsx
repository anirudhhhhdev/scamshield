import { Suspense, lazy, useEffect } from "react";
import { BrowserRouter, Navigate, Route, Routes, useLocation, useNavigate } from "react-router-dom";
import { AuthProvider, useAuth } from "./lib/auth";
import { ToastProvider } from "./lib/toast";
import { wakeServer } from "./lib/api";
import Shell from "./components/Shell";
import WakeBanner from "./components/WakeBanner";
import PublicLayout from "./components/PublicLayout";
import Landing from "./pages/Landing";
import Login from "./pages/Login";
import Check from "./pages/Check";
import Links from "./pages/Links";
import Reports from "./pages/Reports";
import History from "./pages/History";
const Insights = lazy(() => import("./pages/Insights"));
const Model = lazy(() => import("./pages/Model"));
const Account = lazy(() => import("./pages/Account"));
const ForgotPassword = lazy(() => import("./pages/ForgotPassword"));
const ResetPassword = lazy(() => import("./pages/ResetPassword"));
const Help = lazy(() => import("./pages/Help"));
const Privacy = lazy(() => import("./pages/Privacy"));

const KEYS: Record<string, string> = {
  "1": "/app", "2": "/app/links", "3": "/app/reports", "4": "/app/history", "5": "/app/insights", "6": "/app/model", "7": "/app/account",
};

function Hotkeys() {
  const nav = useNavigate();
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const el = e.target as HTMLElement;
      if (e.altKey || e.ctrlKey || e.metaKey || ["INPUT", "TEXTAREA", "SELECT"].includes(el.tagName)) return;
      if (KEYS[e.key]) nav(KEYS[e.key]);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [nav]);
  return null;
}

const wait = (label: string) => <div className="empty">Loading {label}…</div>;

/** Logged-in area. Guests are sent to /login and come back afterwards. */
function RequireAuth() {
  const { user, loading } = useAuth();
  const loc = useLocation();
  if (loading) return wait("your account");
  if (!user) return <Navigate to={`/login?next=${encodeURIComponent(loc.pathname + loc.search)}`} replace />;
  return <><Hotkeys /><Shell /></>;
}

/** PWA share target (B14): the phone's share sheet opens /share?text=…; send it to the checker. */
function ShareTarget() {
  const { user, loading } = useAuth();
  const loc = useLocation();
  if (loading) return wait("ScamShield");
  return <Navigate to={`${user ? "/app" : "/"}${loc.search}`} replace />;
}

function PublicOnly({ children }: { children: React.ReactNode }) {
  const { user, loading } = useAuth();
  if (loading) return wait("your account");
  return user ? <Navigate to="/app" replace /> : <>{children}</>;
}

function Routed() {
  return (
    <Routes>
      <Route path="/" element={<Landing />} />
      <Route path="/login" element={<PublicOnly><Login /></PublicOnly>} />
      <Route path="/forgot-password" element={<Suspense fallback={wait("page")}><ForgotPassword /></Suspense>} />
      <Route path="/reset-password" element={<Suspense fallback={wait("page")}><ResetPassword /></Suspense>} />
      <Route path="/share" element={<ShareTarget />} />
      <Route path="/help" element={<Suspense fallback={wait("help")}><Help /></Suspense>} />
      <Route path="/privacy" element={<Suspense fallback={wait("privacy")}><Privacy /></Suspense>} />
      <Route path="/model" element={<PublicLayout><Suspense fallback={wait("model card")}><Model /></Suspense></PublicLayout>} />
      <Route path="/app" element={<RequireAuth />}>
        <Route index element={<Check />} />
        <Route path="links" element={<Links />} />
        <Route path="reports" element={<Reports />} />
        <Route path="history" element={<History />} />
        <Route path="insights" element={<Suspense fallback={wait("insights")}><Insights /></Suspense>} />
        <Route path="model" element={<Suspense fallback={wait("model card")}><Model /></Suspense>} />
        <Route path="account" element={<Suspense fallback={wait("account")}><Account /></Suspense>} />
        <Route path="*" element={<Navigate to="/app" replace />} />
      </Route>
      {/* old bookmarks from before the landing page existed */}
      {["links", "reports", "history", "insights"].map((p) => (
        <Route key={p} path={`/${p}`} element={<Navigate to={`/app/${p}`} replace />} />
      ))}
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

export default function App() {
  useEffect(() => { wakeServer(); }, []);
  return (
    <BrowserRouter>
      <AuthProvider>
        <ToastProvider>
          <WakeBanner />
          <Routed />
        </ToastProvider>
      </AuthProvider>
    </BrowserRouter>
  );
}
