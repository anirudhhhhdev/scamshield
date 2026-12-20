import type { Span } from "../lib/types";
import { segments } from "../lib/segments";

const RULE_TITLES: Record<string, string> = {
  urgency: "Urgency / threat of block",
  asks_secret: "Asks for OTP / PIN",
  upi_collect: "Collect request / PIN to receive",
  impersonation: "Claims to be bank or officials",
  app_install: "Asks to install an app",
  threat: "Threat",
  money_lure: "Too-good-to-be-true offer",
  fee_first: "Fee before payout",
  risky_link: "Risky link",
  personal_upi: "Suspicious UPI ID",
  format_anomaly: "Odd formatting",
  community_report: "Reported by other users",
};


function title(s: Span) {
  if (s.source === "model") return `Model weight ${(s.weight ?? 0).toFixed(2)} toward scam`;
  return RULE_TITLES[s.rule ?? ""] ?? "Rule";
}

export default function Highlight({ text, spans }: { text: string; spans: Span[] }) {
  return (
    <>
      {segments(text, spans).map((seg, i) =>
        seg.span ? (
          <mark
            key={i}
            className={`hl hl-${seg.span.source}`}
            data-source={seg.span.source}
            style={seg.span.source === "model" ? ({ "--w": seg.span.weight ?? 0.5 } as React.CSSProperties) : undefined}
            title={title(seg.span)}
          >
            {seg.text}
          </mark>
        ) : (
          <span key={i}>{seg.text}</span>
        ),
      )}
    </>
  );
}

export function HighlightLegend() {
  return (
    <div className="legend" aria-label="Highlight legend">
      <span><i style={{ background: "rgba(196,42,31,.26)" }} />model weight (darker = stronger)</span>
      <span><i style={{ background: "rgba(196,42,31,.10)", boxShadow: "inset 0 -2px 0 #c42a1f" }} />red-flag rule</span>
      <span><i style={{ background: "#f5e5c6", boxShadow: "inset 0 -2px 0 #a86400" }} />reported by users</span>
    </div>
  );
}
