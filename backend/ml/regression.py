"""Score the hand-written regression messages (tests/data/handwritten_messages.jsonl).

These are HAND-WRITTEN test cases, not real user messages. They are split into
  dev      - used while fixing rules / the model
  holdout  - written before any fix and scored only at the end; never used for tuning

    python -m ml.regression --tag baseline            # writes experiments/results/regression-<tag>-<stamp>/

Pass rules (see `passes`):
  expect=safe -> status "decided" and verdict at most `max_verdict` (default Safe)
  expect=scam -> status "decided" and verdict at least `min_verdict` (default Suspicious);
                 when `category` / `rules` are given they must match too
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
DATA = BACKEND / "tests" / "data" / "handwritten_messages.jsonl"
RESULTS = BACKEND.parent / "experiments" / "results"
ORDER = {"Safe": 0, "Suspicious": 1, "Scam": 2}


def load(split: str | None = None) -> list[dict]:
    rows = [json.loads(line) for line in DATA.read_text(encoding="utf-8").splitlines() if line.strip()]
    return [r for r in rows if split is None or r["split"] == split]


def passes(case: dict, result: dict) -> tuple[bool, str]:
    v, status = result["verdict"], result["status"]
    if status != "decided":
        return False, f"abstained ({', '.join(r['id'] for r in result['abstain_reasons'])})"
    if case["expect"] == "safe":
        mx = case.get("max_verdict", "Safe")
        return (ORDER[v] <= ORDER[mx], f"{v} {result['score']}")
    mn = case.get("min_verdict", "Suspicious")
    if ORDER[v] < ORDER[mn]:
        return False, f"{v} {result['score']}"
    if case.get("category") and result["category"] != case["category"]:
        return False, f"{v} {result['score']} but category {result['category']}"
    hit = {f["id"] for f in result["flags"] if f["hit"]}
    missing = [r for r in case.get("rules", []) if r not in hit]
    if missing:
        return False, f"{v} {result['score']} but rule(s) {missing} did not fire"
    return True, f"{v} {result['score']}"


def score(rows: list[dict]) -> list[dict]:
    from app.services.analyzer import analyze
    from app.services.classifier import get_model, load_model
    load_model()
    model = get_model()
    out = []
    for case in rows:
        r = analyze(case["text"], case.get("sender"), {}, model)
        ok, why = passes(case, r)
        out.append({"id": case["id"], "split": case["split"], "expect": case["expect"], "pass": ok, "detail": why,
                    "verdict": r["verdict"], "score": r["score"], "status": r["status"], "category": r["category"],
                    "flags_hit": [f["id"] for f in r["flags"] if f["hit"]], "text": case["text"]})
    return out


def summarize(results: list[dict]) -> dict:
    summ = {}
    for split in ("dev", "holdout"):
        rs = [r for r in results if r["split"] == split]
        for exp in ("safe", "scam", "all"):
            sub = [r for r in rs if exp == "all" or r["expect"] == exp]
            if sub:
                summ[f"{split}_{exp}"] = {"passed": sum(r["pass"] for r in sub), "total": len(sub),
                                          "rate": round(sum(r["pass"] for r in sub) / len(sub), 3)}
    return summ


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="run")
    ap.add_argument("--split", choices=["dev", "holdout", "all"], default="all")
    args = ap.parse_args()
    from app.services.classifier import model_status
    results = score(load(None if args.split == "all" else args.split))
    summ = summarize(results)
    out = RESULTS / f"regression-{args.tag}-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    out.mkdir(parents=True, exist_ok=True)
    meta = {"tag": args.tag, "model_version": model_status()["version"], "data": str(DATA.relative_to(BACKEND.parent)),
            "note": "Hand-written test messages, not real data.", "summary": summ}
    (out / "results.json").write_text(json.dumps(meta | {"results": results}, indent=2, ensure_ascii=False))
    lines = [f"# Regression run `{args.tag}` (model {meta['model_version']})", "",
             "Hand-written test messages, not real data.", "", "| set | passed |", "|---|---|"]
    lines += [f"| {k} | {v['passed']}/{v['total']} ({v['rate']:.0%}) |" for k, v in summ.items()]
    lines += ["", "| id | split | expect | pass | result | flags |", "|---|---|---|---|---|---|"]
    lines += [f"| {r['id']} | {r['split']} | {r['expect']} | {'yes' if r['pass'] else '**no**'} | {r['detail']} | "
              f"{', '.join(r['flags_hit'])} |" for r in results]
    (out / "summary.md").write_text("\n".join(lines) + "\n")
    print(json.dumps(summ, indent=1))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
