import { describe, expect, it } from "vitest";
import { analysis } from "../test/fixtures";
import { reasonLine, shareText } from "./verdict";

describe("reason and share text", () => {
  it("never calls a flagged message similar to a normal type", () => {
    const a = analysis({ flags: [], category: "personal", category_label: "Personal" });
    expect(reasonLine(a)).toBe("The wording is similar to known scam messages.");
    expect(shareText(a)).not.toMatch(/personal/i);
  });
  it("never names a scam type in a likely-legitimate result", () => {
    expect(reasonLine(analysis({ verdict: "Safe", flags: [] }))).toBe("No red flags found.");
  });
  it("names the scam type when it fits", () => {
    expect(reasonLine(analysis({ flags: [] }))).toMatch(/kyc \/ bank impersonation/);
    expect(shareText(analysis(), "Pay now")).toMatch(/\(KYC \/ bank impersonation\)\.[\s\S]*Pay now/);
  });
});
