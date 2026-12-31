import { describe, expect, it } from "vitest";
import { render, screen, within } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import VerdictPanel from "./VerdictPanel";
import { analysis } from "../test/fixtures";

const renderPanel = (a = analysis()) => render(<MemoryRouter><VerdictPanel a={a} /></MemoryRouter>);

describe("VerdictPanel", () => {
  it("shows a decided verdict with score, calibrated probability and confidence", () => {
    renderPanel();
    expect(screen.getByTestId("verdict")).toHaveTextContent("Potential scam");
    expect(screen.getByTestId("score")).toHaveTextContent("88");
    expect(screen.getByTestId("confidence")).toHaveTextContent("high");
    expect(screen.getByText(/91\.0%/)).toBeInTheDocument();
    expect(screen.queryByTestId("abstain")).not.toBeInTheDocument();
  });

  it("says that word lists decided, not the model, for a message in an Indian script", () => {
    renderPanel(analysis({ language: "Telugu", confidence_level: "medium" }));
    expect(screen.getByTestId("native-note")).toHaveTextContent("word lists for Telugu decided");
    expect(screen.getByTestId("confidence")).toHaveTextContent("word lists only");
    expect(screen.queryByText(/91\.0%/)).not.toBeInTheDocument();
  });

  it("shows no 0 score when nothing was found in such a message", () => {
    renderPanel(analysis({ language: "Tamil", status: "insufficient_confidence", verdict: "Safe", score: 0, flags: [],
      abstain_reasons: [{ id: "native_none", text: "We found no scam signs, but our checks for Tamil are basic." }] }));
    expect(screen.getByTestId("reason")).toHaveTextContent("basic");
    expect(screen.getByTestId("simple-verdict")).not.toHaveTextContent(/out of 100/);
  });

  it("links to the help page", () => {
    renderPanel();
    expect(screen.getByTestId("get-help")).toHaveAttribute("href", "/help");
  });

  it("places meter ticks at the model's operating points, not fixed numbers", () => {
    renderPanel();
    const meter = screen.getByRole("meter");
    expect(within(meter).getByText("60")).toBeInTheDocument();
    expect(within(meter).getByText("71")).toBeInTheDocument();
    expect(within(meter).queryByText("35")).not.toBeInTheDocument();
  });

  it("renders the insufficient-confidence state with its reasons", () => {
    renderPanel(analysis({
      status: "insufficient_confidence",
      verdict: "Safe",
      score: 20,
      confidence_level: "low",
      abstain_reasons: [{ id: "too_short", text: "The message is too short to judge from its wording." }],
    }));
    expect(screen.getByTestId("verdict")).toHaveTextContent("Uncertain. Treat it with caution");
    // B13: never hint that an undecided message "would be Safe"
    expect(screen.queryByText(/would be/i)).not.toBeInTheDocument();
    expect(screen.queryByTestId("leaning")).not.toBeInTheDocument();
    const box = screen.getByTestId("abstain");
    expect(within(box).getByText(/too short/)).toBeInTheDocument();
    expect(screen.getByTestId("confidence")).toHaveTextContent("low");
  });

  it("explains a medium confidence as an override", () => {
    renderPanel(analysis({ confidence_level: "medium" }));
    expect(screen.getByTestId("confidence")).toHaveTextContent(/overrode the model/);
  });

  it("lists red flags that fired before the ones that did not", () => {
    renderPanel();
    const items = screen.getByRole("list", { name: /red flag checklist/i }).querySelectorAll("li");
    expect(items[0]).toHaveAttribute("data-flag", "urgency");
    expect(items[0]).toHaveAttribute("data-hit", "true");
  });

  it("shows the simple view first: reason, three actions and a share button; details are collapsed", () => {
    renderPanel();
    expect(screen.getByTestId("reason")).toHaveTextContent("Creates urgency.");
    expect(screen.getByTestId("why")).toHaveTextContent(/warning signs, not proof/i);
    expect(screen.getByTestId("disclaimer")).toHaveTextContent(/cannot guarantee that a message is safe/i);
    const actions = screen.getByRole("list", { name: /what to do now/i });
    expect(within(actions).getAllByRole("listitem")).toHaveLength(3);
    expect(within(actions).getByText("1930")).toHaveAttribute("href", "tel:1930");
    expect(screen.getByTestId("share-warning")).toBeInTheDocument();
    expect(screen.getByTestId("tech-details")).not.toHaveAttribute("open");
  });

  it("a Safe verdict shows a tip, not the scam actions or the share button", () => {
    renderPanel(analysis({ verdict: "Safe", score: 3, flags: [], advice: ["Looks like a routine alert."] }));
    expect(screen.getByTestId("verdict")).toHaveTextContent("Likely legitimate"); // never a flat "Safe"
    expect(screen.getByTestId("disclaimer")).toBeInTheDocument();
    expect(screen.queryByRole("list", { name: /what to do now/i })).not.toBeInTheDocument();
    expect(screen.queryByTestId("share-warning")).not.toBeInTheDocument();
    expect(screen.getByText(/routine alert/, { selector: "p.tip" })).toBeInTheDocument();
  });
});
