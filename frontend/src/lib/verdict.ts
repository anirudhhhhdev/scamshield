import { SAFE_CATEGORIES, type Analysis, type Flag, type Verdict } from "./types";

/** Words shown to people. The API keeps Safe / Suspicious / Scam; no result is ever a promise. */
export const VERDICT_LABEL: Record<Verdict, string> = {
  Scam: "Potential scam",
  Suspicious: "Needs verification",
  Safe: "Likely legitimate",
};
export const UNSURE_LABEL = "Uncertain. Treat it with caution";

export const DISCLAIMER =
  "This is an automated risk assessment. ScamShield can be wrong and cannot guarantee that a message is safe.";

/** Strongest sign first. "Then asks you to pay" only makes sense after another sign, so it comes last. */
export function hitFlags(a: Analysis): Flag[] {
  const order = (f: Flag) => (f.id === "asks_action" ? -1 : f.weight);
  return a.flags.filter((f) => f.hit).sort((x, y) => order(y) - order(x));
}

/** One-line reason for the simple view: the strongest red flag, or what the model saw. */
export function reasonLine(a: Analysis): string {
  const hit = hitFlags(a)[0];
  if (a.status === "insufficient_confidence") {
    return hit ? `${hit.label}, but there isn't enough to decide either way.`
      : a.abstain_reasons[0]?.text ?? "There isn't enough in this message to decide.";
  }
  if (hit) return hit.label + (a.verdict === "Safe" ? " (a weak sign on its own)." : ".");
  // the type guess is a separate model, so it can disagree with the verdict: only show it when it fits
  const normalType = SAFE_CATEGORIES.includes(a.category);
  if (a.verdict === "Safe") return normalType ? `No red flags found. It reads like: ${a.category_label.toLowerCase()}.` : "No red flags found.";
  return normalType ? "The wording is similar to known scam messages."
    : `The wording is very similar to known ${a.category_label.toLowerCase()} messages.`;
}

export function shareText(a: Analysis, message?: string) {
  const what = a.status === "insufficient_confidence" ? "could be a scam" : `looks like a ${a.verdict === "Scam" ? "scam" : "suspicious message"}`;
  const excerpt = message ? `\n\nMessage: "${message.trim().slice(0, 160)}${message.trim().length > 160 ? "…" : ""}"` : "";
  return `Warning: a message going around ${what}${SAFE_CATEGORIES.includes(a.category) ? "" : ` (${a.category_label})`}.` +
    "\n- Don't click any link in it\n- Don't share any OTP, PIN or password\n- Lost money? Call 1930 or report at cybercrime.gov.in" +
    excerpt + "\n\nChecked with ScamShield";
}
