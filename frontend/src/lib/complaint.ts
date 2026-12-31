/** Turns the answers on the help page into text for a complaint. Runs in the browser only; nothing is sent or saved. */
export type Complaint = {
  when: string; amount: string; paidBy: string; bank: string; txn: string; scammer: string; story: string;
};
export const EMPTY: Complaint = { when: "", amount: "", paidBy: "", bank: "", txn: "", scammer: "", story: "" };
export const PAID_BY = ["UPI", "Debit or credit card", "Net banking", "Bank transfer (IMPS, NEFT, RTGS)", "Wallet", "Cash or gift card", "No money was lost"];
const NO_LOSS = PAID_BY[PAID_BY.length - 1];

/** "2026-12-31T21:05" -> "31 December 2026, 9:05 pm" */
export function readableDate(v: string): string {
  const d = new Date(v);
  if (!v || Number.isNaN(d.getTime())) return "";
  const time = d.toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit", hour12: true }).toLowerCase();
  return `${d.getDate()} ${d.toLocaleString("en-US", { month: "long" })} ${d.getFullYear()}, ${time.replace(/\s/g, " ")}`;
}

export function complaintText(c: Complaint): string {
  const t = Object.fromEntries(Object.entries(c).map(([k, v]) => [k, v.trim()])) as Complaint;
  const lost = t.paidBy !== NO_LOSS;
  const facts = [
    ["Date and time", readableDate(t.when)],
    ["Amount lost", lost && t.amount ? `Rs ${t.amount.replace(/^(rs\.?|₹|inr)\s*/i, "")}` : lost ? "" : "None"],
    ["Paid by", lost ? t.paidBy : ""],
    ["My bank, card or wallet", t.bank],
    ["Transaction ID / UTR", lost ? t.txn : ""],
    ["Phone number, UPI ID, account or link of the fraudster", t.scammer],
  ].map(([k, v]) => `${k}: ${v || (lost || k !== "Paid by" && k !== "Transaction ID / UTR" ? "[fill in]" : "")}`)
    .filter((l) => !l.endsWith(": "));
  return ["Subject: Complaint about online fraud", "",
    "I want to report an online fraud. The details are:", "", ...facts, "",
    "What happened:", t.story || "[fill in: who contacted you, what they said, what you did]", "",
    lost ? "Please register my complaint, and ask the banks concerned to hold the money and trace the account that received it."
      : "Please register my complaint and act against the numbers, accounts or links given above.",
    "I have kept the messages, call records, screenshots and bank statement and can provide them."].join("\n");
}
