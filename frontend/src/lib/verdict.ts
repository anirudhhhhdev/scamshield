import type { Analysis } from "./types";

/** One-line reason for the simple view: the strongest red flag, or what the model saw. */
export function reasonLine(a: Analysis): string {
  const hit = [...a.flags].filter((f) => f.hit).sort((x, y) => y.weight - x.weight)[0];
  if (a.status === "insufficient_confidence") {
    return hit ? `${hit.label}, but there isn't enough to decide either way.`
      : a.abstain_reasons[0]?.text ?? "There isn't enough in this message to decide.";
  }
  if (hit) return hit.label + (a.verdict === "Safe" ? " (a weak sign on its own)." : ".");
  if (a.verdict === "Safe") return `No red flags found. It reads like: ${a.category_label.toLowerCase()}.`;
  return `The wording is very similar to known ${a.category_label.toLowerCase()} messages.`;
}

export function shareText(a: Analysis, message?: string) {
  const what = a.status === "insufficient_confidence" ? "could be a scam" : `looks like a ${a.verdict === "Scam" ? "scam" : "suspicious message"}`;
  const excerpt = message ? `\n\nMessage: "${message.trim().slice(0, 160)}${message.trim().length > 160 ? "…" : ""}"` : "";
  return `Warning: a message going around ${what} (${a.category_label}).` +
    "\n- Don't click any link in it\n- Don't share any OTP, PIN or password\n- Lost money? Call 1930 or report at cybercrime.gov.in" +
    excerpt + "\n\nChecked with ScamShield";
}
