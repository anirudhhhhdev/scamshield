import { describe, expect, it } from "vitest";
import { complaintText, EMPTY, readableDate } from "./complaint";

describe("complaintText", () => {
  it("writes every answer into the complaint", () => {
    const t = complaintText({ when: "2026-12-31T21:05", amount: "₹ 12,500", paidBy: "UPI", bank: "SBI", txn: "436512345678",
      scammer: "refund@ybl, 98765 43210", story: "A caller said my KYC had expired." });
    for (const s of ["31 December 2026, 9:05 pm", "Rs 12,500", "Paid by: UPI", "SBI", "436512345678", "refund@ybl", "KYC had expired"]) expect(t).toContain(s);
    expect(t).not.toContain("[fill in");
  });
  it("marks what is still missing", () => {
    expect(complaintText(EMPTY).match(/\[fill in/g)).toHaveLength(7);
  });
  it("does not ask for a transaction when no money was lost", () => {
    const t = complaintText({ ...EMPTY, paidBy: "No money was lost", amount: "500" });
    expect(t).toContain("Amount lost: None");
    expect(t).not.toMatch(/Transaction ID|Paid by|hold the money/);
  });
  it("ignores an empty or broken date", () => {
    expect(readableDate("")).toBe("");
    expect(readableDate("abc")).toBe("");
  });
});
