import { useState } from "react";
import { Link } from "react-router-dom";
import PublicLayout from "../components/PublicLayout";
import { api } from "../lib/api";

export default function ForgotPassword() {
  const [email, setEmail] = useState("");
  const [sent, setSent] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await api("/api/auth/forgot-password", { method: "POST", json: { email } });
      setSent(true);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <PublicLayout className="narrow">
      <h1>Reset your password</h1>
      {sent ? (
        <p role="status" data-testid="reset-sent">
          If an account exists for <b>{email}</b>, a reset link is on its way. It works once and expires soon, so check
          your spam folder too.
        </p>
      ) : (
        <form className="stack" onSubmit={submit}>
          <p className="muted">Enter the e-mail address of your account and we'll send you a link.</p>
          <label className="field">
            <span>Email</span>
            <input className="input" type="email" required value={email} onChange={(e) => setEmail(e.target.value)} autoComplete="email" />
          </label>
          {error && <p className="error" role="alert">{error}</p>}
          <button className="btn" disabled={busy}>{busy ? "Please wait…" : "Send reset link"}</button>
        </form>
      )}
      <p className="small"><Link className="linkbtn" to="/login">Back to sign in</Link></p>
    </PublicLayout>
  );
}
