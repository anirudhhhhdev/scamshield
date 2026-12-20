import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

const html = (status: number) => Promise.resolve(new Response("<html>gateway timeout</html>", { status, headers: { "Content-Type": "text/html" } }));
const json = (body: unknown, status = 200, headers: Record<string, string> = {}) =>
  Promise.resolve(new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json", ...headers } }));

// api.ts keeps "is the server warm" state, so each test loads a fresh copy
async function fresh() {
  vi.resetModules();
  return import("./api");
}

describe("api: cold start (A3)", () => {
  beforeEach(() => { vi.useFakeTimers(); localStorage.clear(); });
  afterEach(() => vi.useRealTimers());

  it("shows the waking state after 3 s and clears it when the answer arrives", async () => {
    const m = await fresh();
    let resolve!: (r: Response) => void;
    vi.spyOn(globalThis, "fetch").mockReturnValue(new Promise((r) => { resolve = r; }));
    const p = m.api("/api/health");
    await vi.advanceTimersByTimeAsync(2900);
    expect(m.serverStatus.isWaking()).toBe(false);
    await vi.advanceTimersByTimeAsync(200);
    expect(m.serverStatus.isWaking()).toBe(true);
    resolve(new Response(JSON.stringify({ status: "ok" }), { headers: { "Content-Type": "application/json" } }));
    await p;
    expect(m.serverStatus.isWaking()).toBe(false);
  });

  it("retries the first request when Vercel's proxy times out", async () => {
    const m = await fresh();
    const f = vi.spyOn(globalThis, "fetch").mockImplementationOnce(() => html(504)).mockImplementationOnce(() => json({ status: "ok" }));
    const p = m.api<{ status: string }>("/api/health");
    await vi.advanceTimersByTimeAsync(2500);
    expect(await p).toEqual({ status: "ok" });
    expect(f).toHaveBeenCalledTimes(2);
  });

  it("does not retry once the server has answered, and does not retry the app's own JSON errors", async () => {
    const m = await fresh();
    const f = vi.spyOn(globalThis, "fetch").mockImplementationOnce(() => json({ status: "ok" }))
      .mockImplementationOnce(() => json({ detail: "Database unavailable" }, 503));
    await m.api("/api/health");
    await expect(m.api("/api/checks")).rejects.toThrow("Database unavailable");
    expect(f).toHaveBeenCalledTimes(2);
  });
});

describe("api: errors", () => {
  it("turns a 429 into a friendly message using Retry-After (A8)", async () => {
    const m = await fresh();
    vi.spyOn(globalThis, "fetch").mockImplementation(() => json({ detail: "Too many checks from your network." }, 429, { "Retry-After": "42" }));
    const err = (await m.api("/api/check/analyze", { method: "POST", json: { text: "x" } }).catch((e) => e)) as InstanceType<typeof m.ApiError>;
    expect(err.status).toBe(429);
    expect(err.retryAfter).toBe(42);
    expect(err.message).toBe("Too many checks from your network. Please wait about 42 seconds and try again.");
  });

  it("explains the 72-byte bcrypt limit for an emoji password under 72 characters (A9)", async () => {
    const m = await fresh();
    const pw = "🔒".repeat(20); // 20 characters, 80 bytes
    expect(pw.length).toBeLessThan(72);
    expect(m.passwordProblem(pw)).toMatch(/72 bytes/);
    expect(m.passwordProblem("correct horse battery")).toBeNull();
    expect(m.passwordProblem("short")).toMatch(/8 characters/);
  });
});
