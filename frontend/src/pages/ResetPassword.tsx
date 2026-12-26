import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import PublicLayout from "../components/PublicLayout";
import { api, passwordProblem } from "../lib/api";
import { useAuth } from "../lib/auth";

/** Opened from the e-mail: /reset-password#token=… */
export default function ResetPassword() {
  const { logout } = useAuth();
  const [token] = useState(() => new URLSearchParams(window.location.hash.slice(1)).get("token"));
  const [password, setPassword] = useState("");
  const [done, setDone] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  // keep the one-time link out of the address bar and the browser history
  useEffect(() => { window.history.replaceState(window.history.state, "", window.location.pathname); }, []);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    const problem = passwordProblem(password);
    if (problem) { setError(problem); return; }
    setBusy(true);
    setError(null);
    try {
      await api("/api/auth/reset-password", { method: "POST", json: { token, new_password: password } });
      logout(); // every old session has ended, including one in this browser
      setDone(true);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <PublicLayout className="narrow">
      <h1>Choose a new password</h1>
      {done ? (
        <p role="status" data-testid="reset-done">Your password has been changed, and every device was signed out. <Link to="/login">Sign in</Link></p>
      ) : !token ? (
        <p role="alert">This link is not complete. <Link to="/forgot-password">Ask for a new one</Link></p>
      ) : (
        <form className="stack" onSubmit={submit}>
          <label className="field">
            <span>New password</span>
            <input className="input" type="password" required minLength={8} value={password}
                   onChange={(e) => setPassword(e.target.value)} autoComplete="new-password" />
          </label>
          <p className="small muted">At least 8 characters.</p>
          {error && <p className="error" role="alert">{error} <Link to="/forgot-password">Ask for a new link</Link></p>}
          <button className="btn" disabled={busy}>{busy ? "Please wait…" : "Change password"}</button>
        </form>
      )}
    </PublicLayout>
  );
}
