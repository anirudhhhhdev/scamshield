"""Tools for a small, consent-based set of REAL messages (B6).

Nothing here downloads data. Messages are pasted in by hand, masked automatically, labelled, and
appended to backend/data/realworld/messages.jsonl. That file is git-ignored: real messages are
private and never committed. See backend/data/realworld/README.md for the consent rules.

    python -m ml.realworld add                 # paste a message, check the masked text, label it
    python -m ml.realworld add --text "..." --label scam --source "forwarded by a friend, consent given"
    python -m ml.realworld export out.jsonl    # masked messages only
    python -m ml.realworld eval --tag v2.1.0   # metrics only (no message text) -> experiments/results/

This data is NOT used for training. If that ever changes it must be stated in the model card.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date, datetime
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
STORE = BACKEND / "data" / "realworld" / "messages.jsonl"
RESULTS = BACKEND.parent / "experiments" / "results"
LABELS = ("scam", "legit")

PHONE = re.compile(r"(?<![\w])(?:\+?91[\s-]?|0)?[6-9]\d{4}[\s-]?\d{5}(?!\d)")
EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b")
UPI_MOBILE = re.compile(r"\b(?:\+?91)?[6-9]\d{9}(@[a-zA-Z][a-zA-Z0-9]{1,31})\b")
# a personal name after a greeting/"from"/"to": 1-3 capitalised words, or an ALL-CAPS run
NAME = re.compile(r"\b(Dear|Hi|Hello|Hey|Mr\.?|Mrs\.?|Ms\.?|Shri|Smt\.?|from|to|by|Beneficiary:?|Name:?)\s+"
                  r"((?:[A-Z][a-z]+|[A-Z]{2,})(?:\s+(?:[A-Z][a-z]+|[A-Z]{2,})){0,2})\b")
NOT_NAMES = {"customer", "sir", "madam", "user", "team", "bank", "your", "you", "the", "a", "an", "our", "all", "dear",
             "sbi", "hdfc", "icici", "axis", "kotak", "pnb", "paytm", "phonepe", "gpay", "google", "amazon", "flipkart",
             "upi", "vpa", "npci", "rbi", "irctc", "uidai", "jio", "airtel", "india", "income", "tax", "post", "a/c",
             "account", "card", "fedex", "dhl", "bluedart", "delhivery", "swiggy", "zomato", "uber", "ola", "police",
             "cbi", "customs", "trai", "mumbai", "delhi", "bangalore", "bengaluru", "chennai", "kolkata", "hyderabad"}


def mask_for_dataset(text: str) -> str:
    """OTP/card/account masking from the app, plus phone numbers, e-mails and personal names.

    Unlike the app's saved-check masking, phones are replaced here too: a dataset must not hold
    anyone's number. Placeholders keep the shape of the message ([PHONE], [NAME], [EMAIL]).
    """
    from app.services.privacy import mask_secrets
    t = mask_secrets(text)
    t = UPI_MOBILE.sub(lambda m: "[PHONE]" + m.group(1), t)
    t = EMAIL.sub("[EMAIL]", t)
    t = PHONE.sub("[PHONE]", t)

    def name(m: re.Match) -> str:
        words = m.group(2).split()
        if words[0].lower().strip(".:") in NOT_NAMES:
            return m.group(0)
        return f"{m.group(1)} [NAME]"
    return NAME.sub(name, t)


def load() -> list[dict]:
    if not STORE.exists():
        return []
    return [json.loads(x) for x in STORE.read_text(encoding="utf-8").splitlines() if x.strip()]


def add(text: str, label: str, source: str, lang: str | None, yes: bool) -> dict:
    if label not in LABELS:
        raise SystemExit(f"label must be one of {LABELS}")
    if not source.strip():
        raise SystemExit("--source is required: say where the message came from and that consent was given")
    masked = mask_for_dataset(text.strip())
    print("\nMasked text that will be saved:\n  " + masked.replace("\n", "\n  "))
    if not yes and input("\nSave this? Check no name/number is left. [y/N] ").strip().lower() != "y":
        raise SystemExit("not saved")
    rows = load()
    row = {"id": f"RW{len(rows) + 1:04d}", "label": label, "lang": lang or "unknown", "text": masked,
           "source": source.strip(), "collected_on": date.today().isoformat(), "masked": True, "consent": True}
    STORE.parent.mkdir(parents=True, exist_ok=True)
    with STORE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"saved {row['id']} -> {STORE}")
    return row


def evaluate(rows: list[dict], tag: str) -> dict:
    from app.services.analyzer import analyze
    from app.services.classifier import get_model, load_model
    load_model()
    model = get_model()
    out = []
    for r in rows:
        a = analyze(r["text"], None, {}, model)
        out.append({"id": r["id"], "label": r["label"], "verdict": a["verdict"], "status": a["status"],
                    "score": a["score"], "category": a["category"]})
    scams = [o for o in out if o["label"] == "scam"]
    legit = [o for o in out if o["label"] == "legit"]

    def rate(xs, pred):
        return round(sum(map(pred, xs)) / len(xs), 3) if xs else None
    summary = {
        "tag": tag, "model_version": model.version, "n": len(out), "n_scam": len(scams), "n_legit": len(legit),
        "scam_flagged_rate": rate(scams, lambda o: o["verdict"] != "Safe"),
        "scam_called_scam_rate": rate(scams, lambda o: o["verdict"] == "Scam"),
        "legit_called_scam_rate": rate(legit, lambda o: o["verdict"] == "Scam"),
        "legit_flagged_rate": rate(legit, lambda o: o["verdict"] != "Safe"),
        "abstain_rate": rate(out, lambda o: o["status"] != "decided"),
        "note": "REAL messages collected with consent, masked. Not used for training. No message text stored here.",
    }
    d = RESULTS / f"realworld-{tag}-{datetime.now():%Y%m%d-%H%M%S}"
    d.mkdir(parents=True)
    (d / "summary.json").write_text(json.dumps(summary, indent=2))
    (d / "per_message.json").write_text(json.dumps(out, indent=2))  # ids and verdicts only
    print(json.dumps(summary, indent=2))
    print(f"-> {d}")
    return summary


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add")
    a.add_argument("--text")
    a.add_argument("--label", choices=LABELS)
    a.add_argument("--source", default="")
    a.add_argument("--lang", choices=["en", "hinglish", "hi", "other"])
    a.add_argument("--yes", action="store_true", help="skip the confirmation prompt")
    e = sub.add_parser("export")
    e.add_argument("path")
    v = sub.add_parser("eval")
    v.add_argument("--tag", required=True)
    args = ap.parse_args(argv)
    if args.cmd == "add":
        text = args.text or (print("Paste the message, then Ctrl+D (Ctrl+Z Enter on Windows):") or sys.stdin.read())
        label = args.label or input("Label [scam/legit]: ").strip().lower()
        source = args.source or input("Where did it come from (and was consent given)? ").strip()
        add(text, label, source, args.lang, args.yes)
    elif args.cmd == "export":
        rows = load()
        Path(args.path).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
        print(f"exported {len(rows)} masked messages -> {args.path}")
    else:
        rows = load()
        if not rows:
            raise SystemExit(f"no messages yet in {STORE} - add some with `python -m ml.realworld add`")
        evaluate(rows, args.tag)


if __name__ == "__main__":
    main()
