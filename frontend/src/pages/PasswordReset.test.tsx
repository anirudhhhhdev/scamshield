import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import ForgotPassword from "./ForgotPassword";
import Login from "./Login";
import ResetPassword from "./ResetPassword";
import { AuthProvider } from "../lib/auth";
import { ToastProvider } from "../lib/toast";
import { jsonResponse } from "../test/fixtures";

const show = (page: React.ReactNode) =>
  render(<MemoryRouter><AuthProvider><ToastProvider>{page}</ToastProvider></AuthProvider></MemoryRouter>);

describe("password reset (A10)", () => {
  beforeEach(() => { localStorage.clear(); window.history.replaceState(null, "", "/"); });

  it.each([[true, 1], [false, 0]])("sign-in page offers it only when the server can send e-mail (%s)", async (on, n) => {
    const f = vi.spyOn(globalThis, "fetch").mockImplementation(() => jsonResponse({ password_reset: on, safe_browsing: false }));
    show(<Login />);
    if (on) await screen.findByText("Forgot password?");
    else await vi.waitFor(() => expect(f).toHaveBeenCalled());
    expect(screen.queryAllByText("Forgot password?")).toHaveLength(n);
  });

  it("gives an answer that does not say whether the account exists", async () => {
    vi.spyOn(globalThis, "fetch").mockImplementation(() => jsonResponse({ detail: "ok" }, 202));
    show(<ForgotPassword />);
    await userEvent.type(screen.getByLabelText("Email"), "a@example.com");
    await userEvent.click(screen.getByRole("button", { name: "Send reset link" }));
    expect(await screen.findByTestId("reset-sent")).toHaveTextContent(/If an account exists for a@example.com/);
  });

  it("removes the token from the address bar and sends it with the new password", async () => {
    window.history.replaceState(null, "", "/reset-password#token=abc.def");
    const f = vi.spyOn(globalThis, "fetch").mockImplementation(() => Promise.resolve(new Response(null, { status: 204 })));
    show(<ResetPassword />);
    expect(window.location.hash).toBe("");
    await userEvent.type(screen.getByLabelText("New password"), "newsecret1");
    await userEvent.click(screen.getByRole("button", { name: "Change password" }));
    expect(await screen.findByTestId("reset-done")).toBeInTheDocument();
    expect(JSON.parse(String(f.mock.calls.at(-1)![1]!.body))).toEqual({ token: "abc.def", new_password: "newsecret1" });
  });

  it("explains a link without a token", () => {
    show(<ResetPassword />);
    expect(screen.getByRole("alert")).toHaveTextContent(/not complete/);
  });
});
