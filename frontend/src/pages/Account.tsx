import { useState } from "react";
import { Download, KeyRound, LogOut, Trash2 } from "lucide-react";
import { api, passwordProblem } from "../lib/api";
import { useAuth } from "../lib/auth";
import { useToast } from "../lib/toast";

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section className="panel section">
      <div className="panel-h"><h2>{title}</h2></div>
      <div className="panel-b" style={{ display: "grid", gap: 12 }}>{children}</div>
    </section>
  );
}

export default function Account() {
  const { user, changePassword, logoutAll, deleteAccount } = useAuth();
  const toast = useToast();
  const demo = Boolean(user?.is_demo);
  const [cur, setCur] = useState("");
  const [nw, setNw] = useState("");
  const [pwErr, setPwErr] = useState<string | null>(null);
  const [delPw, setDelPw] = useState("");
  const [confirm, setConfirm] = useState("");
  const [delErr, setDelErr] = useState<string | null>(null);
  const [busy, setBusy] = useState<string | null>(null);

  async function download() {
    setBusy("export");
    try {
      const data = await api("/api/auth/me/export");
      const url = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], { type: "application/json" }));
      const a = Object.assign(document.createElement("a"), { href: url, download: "scamshield-my-data.json" });
      a.click();
      URL.revokeObjectURL(url);
    } catch (e) {
      toast((e as Error).message, { tone: "error" });
    } finally { setBusy(null); }
  }

  async function wipeChecks() {
    if (!window.confirm("Delete all your saved checks? This cannot be undone.")) return;
    setBusy("wipe");
    try {
      await api("/api/checks", { method: "DELETE" });
      toast("All saved checks were deleted.");
    } catch (e) {
      toast((e as Error).message, { tone: "error" });
    } finally { setBusy(null); }
  }

  async function submitPassword(e: React.FormEvent) {
    e.preventDefault();
    const p = passwordProblem(nw);
    if (p) { setPwErr(p); return; }
    setBusy("pw");
    setPwErr(null);
    try {
      await changePassword(cur, nw);
      setCur(""); setNw("");
      toast("Password changed. Other devices have been signed out.");
    } catch (err) {
      setPwErr((err as Error).message);
    } finally { setBusy(null); }
  }

  async function submitDelete(e: React.FormEvent) {
    e.preventDefault();
    setBusy("del");
    setDelErr(null);
    try {
      await deleteAccount(delPw, confirm);
    } catch (err) {
      setDelErr((err as Error).message);
      setBusy(null);
    }
  }

  return (
    <>
      <div className="page-head">
        <h1>Account</h1>
        <p>{user?.name} · {user?.email}</p>
      </div>
      {demo && <p className="note">This is the shared demo account, so the password can't be changed and it can't be deleted. Sign up to try these.</p>}

      <Section title="Your data">
        <p className="small">Download everything stored about your account, or delete your saved checks. Saved checks are also deleted automatically after 90 days.</p>
        <div className="row" style={{ flexWrap: "wrap" }}>
          <button className="btn ghost" onClick={download} disabled={busy !== null} data-testid="export"><Download size={15} aria-hidden /> Download my data</button>
          <button className="btn ghost" onClick={wipeChecks} disabled={busy !== null} data-testid="wipe-checks"><Trash2 size={15} aria-hidden /> Delete all saved checks</button>
        </div>
      </Section>

      <Section title="Change password">
        <form onSubmit={submitPassword} style={{ display: "grid", gap: 12, maxWidth: 420 }}>
          <label className="field"><span>Current password</span>
            <input className="input" type="password" value={cur} onChange={(e) => setCur(e.target.value)} required autoComplete="current-password" disabled={demo} /></label>
          <label className="field"><span>New password</span>
            <input className="input" type="password" value={nw} onChange={(e) => setNw(e.target.value)} required minLength={8} autoComplete="new-password" disabled={demo} /></label>
          {pwErr && <p className="error" role="alert">{pwErr}</p>}
          <button className="btn" disabled={demo || busy !== null}><KeyRound size={15} aria-hidden /> Change password</button>
        </form>
      </Section>

      <Section title="Sign out everywhere">
        <p className="small">Signs out every phone and browser that is signed in to this account, including this one.</p>
        <div><button className="btn ghost" disabled={demo || busy !== null} onClick={() => logoutAll().catch((e) => toast(e.message, { tone: "error" }))} data-testid="logout-all">
          <LogOut size={15} aria-hidden /> Sign out everywhere</button></div>
      </Section>

      <Section title="Delete account">
        <form onSubmit={submitDelete} style={{ display: "grid", gap: 12, maxWidth: 420 }} data-testid="delete-form">
          <p className="small">Deletes your account, all saved checks and all reports you filed, straight away. This cannot be undone.</p>
          <label className="field"><span>Password</span>
            <input className="input" type="password" value={delPw} onChange={(e) => setDelPw(e.target.value)} required autoComplete="current-password" disabled={demo} /></label>
          <label className="field"><span>Type DELETE to confirm</span>
            <input className="input mono" value={confirm} onChange={(e) => setConfirm(e.target.value)} required disabled={demo} data-testid="delete-confirm" /></label>
          {delErr && <p className="error" role="alert">{delErr}</p>}
          <button className="btn danger-solid" disabled={demo || confirm !== "DELETE" || !delPw || busy !== null} data-testid="delete-account">
            <Trash2 size={15} aria-hidden /> Delete my account</button>
        </form>
      </Section>
    </>
  );
}
