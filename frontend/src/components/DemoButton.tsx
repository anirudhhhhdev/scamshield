import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { PlayCircle } from "lucide-react";
import { useAuth } from "../lib/auth";
import { useToast } from "../lib/toast";

/** One click: signs in to the shared demo account (no password typing) and opens the app (A4). */
export default function DemoButton({ className = "btn ghost" }: { className?: string }) {
  const { demo } = useAuth();
  const nav = useNavigate();
  const toast = useToast();
  const [busy, setBusy] = useState(false);
  async function go() {
    setBusy(true);
    try {
      await demo();
      nav("/app");
    } catch (e) {
      toast((e as Error).message, { tone: "error" });
    } finally {
      setBusy(false);
    }
  }
  return (
    <button type="button" className={className} onClick={go} disabled={busy} data-testid="try-demo">
      <PlayCircle size={16} aria-hidden /> {busy ? "Opening demo…" : "Try the demo"}
    </button>
  );
}
