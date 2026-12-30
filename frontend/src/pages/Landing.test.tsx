import { afterEach, describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import Landing from "./Landing";
import { AuthProvider } from "../lib/auth";
import { ToastProvider } from "../lib/toast";
import { analysis, jsonResponse } from "../test/fixtures";

const renderPage = (path = "/") => render(
  <MemoryRouter initialEntries={[path]}><AuthProvider><ToastProvider><Landing /></ToastProvider></AuthProvider></MemoryRouter>,
);
afterEach(() => vi.unstubAllGlobals());

describe("Landing page", () => {
  it("shows the checker, features, how it works, safety advice and the disclaimer", () => {
    vi.stubGlobal("fetch", vi.fn(() => jsonResponse({ available: true, card: null })));
    renderPage();
    expect(screen.getByTestId("message-input")).toBeInTheDocument();
    expect(screen.getByTestId("features")).toHaveTextContent("Key features");
    expect(screen.getByRole("heading", { name: "How it works" })).toBeInTheDocument();
    expect(screen.getByTestId("safety-info")).toHaveTextContent("1930");
    expect(screen.getByText(/cannot guarantee that a message is safe/i)).toBeInTheDocument();
  });

  it("sends the message and shows the result", async () => {
    vi.stubGlobal("fetch", vi.fn((url: string) => String(url).includes("/analyze")
      ? jsonResponse(analysis()) : jsonResponse({ available: true, card: null })));
    renderPage();
    expect(screen.getByTestId("check-now")).toBeDisabled(); // an empty message cannot be sent
    fireEvent.change(screen.getByTestId("message-input"), { target: { value: "Your KYC is pending" } });
    fireEvent.click(screen.getByTestId("check-now"));
    expect(await screen.findByTestId("verdict")).toHaveTextContent("Potential scam");
  });

  it("shows a clear message when the check fails", async () => {
    vi.stubGlobal("fetch", vi.fn((url: string) => String(url).includes("/analyze")
      ? jsonResponse({ detail: "Something went wrong on our side", status: 500 }, 500) : jsonResponse({ available: true, card: null })));
    renderPage();
    fireEvent.change(screen.getByTestId("message-input"), { target: { value: "Hello there friend" } });
    fireEvent.click(screen.getByTestId("check-now"));
    expect(await screen.findByRole("alert", {}, { timeout: 4000 })).toHaveTextContent("Something went wrong on our side");
  });
});
