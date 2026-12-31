"""Machine-translate English test messages into nine Indian languages (how data/translated/ was made).

    python -m ml.data.translate --model path/to/madlad400-3b-ct2

No public scam-message set with a clear licence exists for these languages, so the messages are SYNTHETIC
twice over: AI-written English messages (CC BY 4.0) put through a translation model on this computer.
They contain translation mistakes and nobody who speaks the languages has checked them. They only show
whether the word lists in app/services/indic.py work at all, not how well they do on real messages.

    practice.csv  17 scam + 17 safe per language, from ushaar_ai_written (its "val" split): word lists were written with it
    test.csv      50 scam + 50 safe per language, from indic_ai_written: only used for the final measurement

Model: MADLAD-400 3B (Google, Apache-2.0) in CTranslate2 format. Needs `pip install ctranslate2 sentencepiece`
(not in requirements: the API never translates anything). About 40 minutes on 4 CPU cores.
"""
from __future__ import annotations

import argparse
import csv
import random
import re
from collections import Counter

from . import indic_ai, registry, ushaar
from .schema import DATA_DIR

OUT = DATA_DIR / "translated"
LANGUAGES = {"te": "Telugu", "ta": "Tamil", "kn": "Kannada", "ml": "Malayalam", "mr": "Marathi", "gu": "Gujarati",
             "pa": "Punjabi", "or": "Odia", "ur": "Urdu"}


# words that show an ushaar_ai_written message is romanised Hindi or Tamil, not English
NOT_ENGLISH = re.compile(r"\b(aap|aapka|aapke|hai|karo|karein|ka|ki|ke|mein|nahi|bhai|unga|irukku|panna|pannunga|ungal|kar|ho|se|ko|"
                         r"bhej\w*|sir ji|la|ku)\b", re.I)


def tidy(text: str) -> str:
    """The model sometimes repeats its last sentence; keep each sentence once."""
    return " ".join(dict.fromkeys(re.split(r"(?<=[.!?।۔|])\s+", text.strip())))


def pick(rows: list[tuple[str, str, int]], per_label: int) -> list[tuple[str, str, int]]:
    """English messages of ordinary length, the same number of scam and safe ones."""
    r, out = random.Random(7), []
    for label in (1, 0):
        chosen = [x for x in rows if x[2] == label and 40 <= len(x[1]) <= 260
                  and (x[1].isascii() or "₹" in x[1])]
        r.shuffle(chosen)
        out += chosen[:per_label]
    ids = Counter(i for i, _, _ in out)
    return [x for x in out if ids[x[0]] == 1]  # messages of one group share an id: drop them


def sources() -> dict[str, list]:
    practice = [(r["group"], r["text"], r["label_binary"]) for r in registry.load(ushaar.NAME) if r["split"] == "val" and not NOT_ENGLISH.search(r["text"])]
    indic_ai.download()
    with indic_ai.RAW_FILE.open(encoding="utf-8", newline="") as f:
        test = [(r["row_id"], r["text"], int(r["label"] == "scam")) for r in csv.DictReader(f)
                if r["language"] == "en" and r["label"] in ("scam", "safe")]
    return {"practice": pick(practice, 20), "test": pick(test, 50)}


def main() -> None:
    import ctranslate2
    import sentencepiece

    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True, help="folder with the CTranslate2 model and sentencepiece.model")
    args = ap.parse_args()
    model = ctranslate2.Translator(args.model, device="cpu", compute_type="int8", intra_threads=3)
    sp = sentencepiece.SentencePieceProcessor(f"{args.model}/sentencepiece.model")
    OUT.mkdir(parents=True, exist_ok=True)
    for name, rows in sources().items():
        with (OUT / f"{name}.csv").open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["source_id", "language", "label", "text", "english"])
            for lang in LANGUAGES:
                order = sorted(rows, key=lambda r: len(r[1]))
                done = {}
                for i in range(0, len(order), 10):
                    batch = order[i:i + 10]
                    tokens = [sp.encode(f"<2{lang}> " + " ".join(r[1].split()), out_type=str) for r in batch]
                    result = model.translate_batch(tokens, beam_size=1, repetition_penalty=1.1,
                                                   max_decoding_length=int(1.9 * max(map(len, tokens))) + 12)
                    done.update({r[0]: tidy(sp.decode(h.hypotheses[0])) for r, h in zip(batch, result, strict=True)})
                w.writerows([r[0], lang, "scam" if r[2] else "safe", done[r[0]], r[1]] for r in rows)
                print(name, lang, flush=True)


if __name__ == "__main__":
    main()
