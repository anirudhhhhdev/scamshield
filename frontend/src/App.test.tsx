import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import App from "./App";
import { jsonResponse } from "./test/fixtures";

function at(path: string) {
  window.history.pushState({}, "", path);
  vi.spyOn(globalThis, "fetch").mockImplementation((input) =>
    String(input) === "/api/model" ? jsonResponse({ available: true, loaded: true, error: null, card: null })
      : jsonResponse({ status: "ok" }));
  render(<App />);
}

describe("routing (A4)", () => {
  beforeEach(() => localStorage.clear());

  it("/ is a public landing page with a paste box, demo button and sign-up", async () => {
    at("/");
    expect(await screen.findByTestId("message-input")).toBeInTheDocument();
    expect(screen.getByTestId("try-demo")).toBeInTheDocument();
    expect(screen.getByTestId("signup")).toHaveAttribute("href", "/login?mode=register");
    expect(screen.getByRole("link", { name: "Privacy" })).toHaveAttribute("href", "/privacy");
  });

  it("guests opening /app/history are sent to sign in", async () => {
    at("/app/history");
    expect(await screen.findByTestId("auth-form")).toBeInTheDocument();
    expect(window.location.search).toContain("next=%2Fapp%2Fhistory");
  });

  it("the share target forwards the shared text to the checker", async () => {
    at("/share?text=Your%20KYC%20expired");
    expect(await screen.findByTestId("message-input")).toHaveValue("Your KYC expired");
  });

  it("/privacy is public", async () => {
    at("/privacy");
    expect(await screen.findByTestId("privacy")).toHaveTextContent(/deleted automatically after 90 days/);
  });
});
