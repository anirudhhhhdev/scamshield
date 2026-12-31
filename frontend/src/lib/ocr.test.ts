import { describe, expect, it } from "vitest";
import { cleanLines, scaleFor, toGrey } from "./ocr";

const line = (text: string, confidence = 92) => ({ text, words: text.split(" ").map(() => ({ confidence })) });

describe("cleanLines", () => {
  it("drops the phone's clock and unsure lines, and moves the number at the top to the sender", () => {
    const r = cleanLines([line("10:42 4G 87%"), line("+91 98765 43210"), line("Your KYC is pending."), line("~ |}", 90),
      line("wallpaper rubbish", 20), line("Call now", 80), line("10:41 am")]);
    expect(r.text).toBe("Your KYC is pending. Call now");
    expect(r.sender).toBe("+91 98765 43210");
    expect(r.confidence).toBeGreaterThan(85);
  });

  it("keeps message lines with prices and times in any script", () => {
    const lines = ["રજીસ્ટ્રેશન ફી 3.999 ચૂકવવી પડશે", "9.30 pm tonight your power will be cut", "रात 9:15 बजे तक कॉल करें"];
    expect(cleanLines(lines.map((l) => line(l))).text).toBe(lines.join(" "));
  });

  it("does not turn a message that is only a number into a sender", () => {
    expect(cleanLines([line("+91 98765 43210")])).toMatchObject({ text: "+91 98765 43210", sender: undefined });
  });

  it("copes with an empty picture and never returns more than the message box holds", () => {
    expect(cleanLines([])).toMatchObject({ text: "", confidence: 0 });
    expect(cleanLines([line("scam ".repeat(900))]).text).toHaveLength(2000);
  });
});

describe("picture preparation", () => {
  it("enlarges small pictures and shrinks huge ones", () => {
    expect(scaleFor(480, 900)).toBeCloseTo(1000 / 480);
    expect(scaleFor(1080, 2400)).toBe(1);
    expect(scaleFor(4000, 5000)).toBeCloseTo(0.5);
  });

  it("turns dark mode into dark letters on white", () => {
    const px = new Uint8ClampedArray([10, 10, 10, 255, 10, 10, 10, 255, 240, 240, 240, 255]);
    toGrey(px);
    expect([px[0], px[8]]).toEqual([245, 15]);
    const light = new Uint8ClampedArray([255, 255, 255, 255, 0, 0, 0, 255]);
    toGrey(light);
    expect([light[0], light[4]]).toEqual([255, 0]);
  });
});
