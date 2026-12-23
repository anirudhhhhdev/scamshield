import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import Account from "./Account";
import { AuthProvider } from "../lib/auth";
import { ToastProvider } from "../lib/toast";
import { jsonResponse } from "../test/fixtures";

describe("Account page (A10)", () => {
  beforeEach(() => localStorage.clear());

  it("only enables Delete after the password and the typed word DELETE, then calls DELETE /api/auth/me", async () => {
    localStorage.setItem("scamshield.token", "t");
    const f = vi.spyOn(globalThis, "fetch").mockImplementation((input, init) => {
      if (String(input) === "/api/auth/me" && !init?.method) return jsonResponse({ id: "1", name: "Asha", email: "a@x.in" });
      return Promise.resolve(new Response(null, { status: 204 }));
    });
    render(<MemoryRouter><AuthProvider><ToastProvider><Account /></ToastProvider></AuthProvider></MemoryRouter>);
    await screen.findByText(/Asha/);
    const del = screen.getByTestId("delete-account");
    expect(del).toBeDisabled();
    await userEvent.type(screen.getAllByLabelText("Password").at(-1)!, "secret123");
    await userEvent.type(screen.getByTestId("delete-confirm"), "delete");
    expect(del).toBeDisabled();
    await userEvent.clear(screen.getByTestId("delete-confirm"));
    await userEvent.type(screen.getByTestId("delete-confirm"), "DELETE");
    expect(del).toBeEnabled();
    await userEvent.click(del);
    const call = f.mock.calls.find(([u, i]) => String(u) === "/api/auth/me" && i?.method === "DELETE");
    expect(JSON.parse(String(call![1]!.body))).toEqual({ password: "secret123", confirm: "DELETE" });
    expect(localStorage.getItem("scamshield.token")).toBeNull();
  });

  it("the demo account cannot change password or delete", async () => {
    localStorage.setItem("scamshield.token", "t");
    vi.spyOn(globalThis, "fetch").mockImplementation(() => jsonResponse({ id: "d", name: "Priya (demo)", email: "demo@scamshield.app", is_demo: true }));
    render(<MemoryRouter><AuthProvider><ToastProvider><Account /></ToastProvider></AuthProvider></MemoryRouter>);
    expect(await screen.findByText(/shared demo account/)).toBeInTheDocument();
    expect(screen.getByTestId("logout-all")).toBeDisabled();
    expect(screen.getByTestId("delete-account")).toBeDisabled();
  });
});
