import { useSearchParams } from "react-router-dom";
import Analyzer from "../components/Analyzer";

export default function Check() {
  const [params] = useSearchParams();
  // ?text= comes from the PWA share target (B14) or from the landing page's "Save" hand-off
  const shared = [params.get("text"), params.get("url")].filter(Boolean).join(" ").slice(0, 2000);
  return (
    <>
      <div className="page-head">
        <h1>Check a message</h1>
        <p>Paste an SMS, WhatsApp message or payment request, then press Check.</p>
      </div>
      <Analyzer initialText={shared} autoFocus={!shared} />
    </>
  );
}
