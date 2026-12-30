const TOKEN_KEY = "scamshield.token";

export class ApiError extends Error {
  status: number;
  retryAfter: number | null;
  constructor(status: number, message: string, retryAfter: number | null = null) {
    super(message);
    this.status = status;
    this.retryAfter = retryAfter;
  }
}

export const tokenStore = {
  get: () => {
    try { return localStorage.getItem(TOKEN_KEY); } catch { return null; }
  },
  set: (t: string | null) => {
    try {
      if (t) localStorage.setItem(TOKEN_KEY, t);
      else localStorage.removeItem(TOKEN_KEY);
    } catch { /* ignore */ }
  },
};

/* ---- cold-start tracking (A3) ----------------------------------------------------------------
 * The free Render server sleeps after 15 idle minutes and takes up to a minute to wake.
 * Any request that has not answered after SLOW_MS marks the server as "waking"; the
 * WakeBanner component shows a message while that is true. No external pinger is used.
 */
export const SLOW_MS = 3000;
let waking = false;
let warm = false; // set after the first answer from our own backend
let pending = 0;
const listeners = new Set<() => void>();
const emit = () => listeners.forEach((l) => l());
const setWaking = (v: boolean) => { if (waking !== v) { waking = v; emit(); } };

export const serverStatus = {
  subscribe(l: () => void) { listeners.add(l); return () => { listeners.delete(l); }; },
  isWaking: () => waking,
};

/** Statuses Vercel's proxy returns when the sleeping backend does not answer in time. */
const PROXY_TIMEOUT = new Set([502, 503, 504]);
const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));

async function fetchTracked(path: string, init: RequestInit): Promise<Response> {
  pending += 1;
  const timer = setTimeout(() => setWaking(true), SLOW_MS);
  try {
    // Until the server has answered once, retry a proxy timeout or a network error twice:
    // the first request after a sleep is the one most likely to time out.
    for (let attempt = 0; ; attempt++) {
      try {
        const res = await fetch(path, init);
        const fromProxy = PROXY_TIMEOUT.has(res.status) && !(res.headers.get("content-type") ?? "").includes("json");
        if (fromProxy && !warm && attempt < 2) { setWaking(true); await sleep(2000 * (attempt + 1)); continue; }
        if (!fromProxy) warm = true;
        return res;
      } catch (e) {
        if ((e as Error).name === "AbortError" || warm || attempt >= 2) throw e;
        setWaking(true);
        await sleep(2000 * (attempt + 1));
      }
    }
  } finally {
    clearTimeout(timer);
    pending -= 1;
    if (pending === 0) setWaking(false);
  }
}

/** Fire-and-forget health ping on app load, so the server starts waking while the page renders. */
export function wakeServer() {
  // read the answer to the end: an unread body keeps the connection open
  fetchTracked("/api/health", { method: "GET" }).then((r) => r.text()).catch(() => { /* the banner already explains */ });
}

export function friendlyRateLimit(retryAfter: number | null, fallback: string) {
  if (!retryAfter) return fallback;
  const wait = retryAfter < 90 ? `${retryAfter} seconds` : `${Math.ceil(retryAfter / 60)} minutes`;
  return `${fallback.replace(/\.$/, "")}. Please wait about ${wait} and try again.`;
}

export async function api<T = unknown>(path: string, opts: RequestInit & { json?: unknown } = {}): Promise<T> {
  const headers = new Headers(opts.headers);
  const token = tokenStore.get();
  if (token) headers.set("Authorization", `Bearer ${token}`);
  let body = opts.body;
  if (opts.json !== undefined) {
    headers.set("Content-Type", "application/json");
    body = JSON.stringify(opts.json);
  }
  let res: Response;
  try {
    res = await fetchTracked(path, { ...opts, headers, body });
  } catch (e) {
    if ((e as Error).name === "AbortError") throw e;
    throw new ApiError(0, "Can't reach the server. Check your internet connection and try again.");
  }
  if (res.status === 204) return undefined as T;
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const detail = (data as { detail?: unknown }).detail;
    let msg = typeof detail === "string" ? detail
      : Array.isArray(detail) ? detail.map((d: { msg?: string }) => d.msg).join(", ")
      : PROXY_TIMEOUT.has(res.status) ? "The server is still waking up. Please try again in a few seconds."
      : `Request failed (${res.status})`;
    const ra = Number(res.headers.get("Retry-After")) || null;
    if (res.status === 429) msg = friendlyRateLimit(ra, msg || "Too many requests");
    if (res.status === 401 && token) tokenStore.set(null);
    throw new ApiError(res.status, msg, ra);
  }
  return data as T;
}

/** bcrypt only uses the first 72 bytes of a password; the API rejects longer ones (A9). */
export function passwordProblem(pw: string): string | null {
  if (pw.length < 8) return "Use at least 8 characters.";
  if (new TextEncoder().encode(pw).length > 72) {
    return "This password is too long. The limit is 72 bytes, and emoji or non-English letters use 2–4 bytes each. Try a shorter one.";
  }
  return null;
}
