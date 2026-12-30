import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { act, fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import Analyzer from "./Analyzer";
import { ToastProvider } from "../lib/toast";
import { analysis, jsonResponse } from "../test/fixtures";

function setup(guest = false) {
  const f = vi.spyOn(globalThis, "fetch").mockImplementation((input) =>
    String(input) === "/api/model" ? jsonResponse({ available: true, loaded: true, error: null, card: null }) : jsonResponse(analysis()));
  render(<MemoryRouter><ToastProvider><Analyzer guest={guest} /></ToastProvider></MemoryRouter>);
  const analyzeCalls = () => f.mock.calls.filter(([u]) => String(u) === "/api/check/analyze").length;
  return { f, analyzeCalls };
}

describe("Analyzer (B12, B1)", () => {
  beforeEach(() => { vi.useFakeTimers(); localStorage.clear(); });
  afterEach(() => vi.useRealTimers());

  it("waits ~700 ms after typing and ignores messages under 15 characters", async () => {
    const { analyzeCalls } = setup();
    const box = screen.getByTestId("message-input");
    fireEvent.change(box, { target: { value: "hello there" } }); // 11 chars
    await act(() => vi.advanceTimersByTimeAsync(1000));
    expect(analyzeCalls()).toBe(0);
    fireEvent.change(box, { target: { value: "hello there, your KYC" } });
    await act(() => vi.advanceTimersByTimeAsync(600));
    expect(analyzeCalls()).toBe(0);
    await act(() => vi.advanceTimersByTimeAsync(150));
    expect(analyzeCalls()).toBe(1);
  });

  it("the Check button analyses straight away, even short text", async () => {
    const { analyzeCalls } = setup();
    fireEvent.change(screen.getByTestId("message-input"), { target: { value: "OTP?" } });
    fireEvent.click(screen.getByTestId("check-now"));
    await act(() => vi.advanceTimersByTimeAsync(10));
    expect(analyzeCalls()).toBe(1);
    expect(screen.getByTestId("simple-verdict")).toBeInTheDocument();
  });

  it("guests get no Save button; the placeholder explains the safety floor", () => {
    setup(true);
    expect(screen.queryByTestId("save-check")).not.toBeInTheDocument();
    expect(screen.getByTestId("safety-floor")).toHaveTextContent(/never shown as likely legitimate/);
  });
});
