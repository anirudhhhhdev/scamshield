import type { Span } from "./types";

const PRIORITY = { report: 3, rule: 2, model: 1 } as const;

export type Seg = { text: string; span: Span | null };

/** Splits text into segments; where spans overlap the highest-priority source wins. */
export function segments(text: string, spans: Span[]): Seg[] {
  const owner: (Span | null)[] = new Array(text.length).fill(null);
  for (const s of spans) {
    for (let i = Math.max(0, s.start); i < Math.min(text.length, s.end); i++) {
      const cur = owner[i];
      if (!cur || PRIORITY[s.source] > PRIORITY[cur.source] ||
          (s.source === cur.source && (s.weight ?? 1) > (cur.weight ?? 1))) owner[i] = s;
    }
  }
  const out: Seg[] = [];
  for (let i = 0; i < text.length; i++) {
    const last = out[out.length - 1];
    if (last && last.span === owner[i]) last.text += text[i];
    else out.push({ text: text[i], span: owner[i] });
  }
  return out;
}
