"""
chunk_verses.py
---------------
Validates the raw corpus from prepare_corpus.py and produces the final
gita_corpus.json used by all downstream modules.

Output: data/gita_corpus.json
Run:    python data/chunk_verses.py
"""

import json
from pathlib import Path

RAW_PATH = Path(__file__).parent / "gita_corpus_raw.json"
OUT_PATH = Path(__file__).parent / "gita_corpus.json"


def main():
    if not RAW_PATH.exists():
        print(f"ERROR: {RAW_PATH} not found. Run prepare_corpus.py first.")
        return

    with open(RAW_PATH, encoding="utf-8") as f:
        corpus = json.load(f)

    print(f"Loaded {len(corpus)} records from raw corpus.")

    # Fix: reassign verse_ids correctly based on actual chapter+verse numbers
    for rec in corpus:
        ch = int(rec["chapter"])
        vs = int(rec["verse"])
        rec["verse_id"] = f"BG_CH{ch:02d}_V{vs:02d}"
        # iast is optional — set empty string if missing
        if not rec.get("iast"):
            rec["iast"] = ""

    # Deduplicate by verse_id (keep last occurrence)
    seen = {}
    for rec in corpus:
        seen[rec["verse_id"]] = rec
    corpus = list(seen.values())

    # Validate required fields (iast is optional)
    errors = []
    for idx, rec in enumerate(corpus):
        for field in ["verse_id", "chapter", "verse", "sanskrit_raw", "english_gloss"]:
            if not rec.get(field):
                errors.append(f"Record {idx} ({rec.get('verse_id','?')}): missing '{field}'")

    if errors:
        print(f"\nValidation issues ({len(errors)}):")
        for e in errors[:20]:  # show first 20 only
            print(f"  ⚠  {e}")
        if len(errors) > 20:
            print(f"  ... and {len(errors)-20} more")
    else:
        print("All records valid.")

    # Sort by chapter, verse
    corpus.sort(key=lambda r: (int(r["chapter"]), int(r["verse"])))

    # Write final corpus
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(corpus, f, ensure_ascii=False, indent=2)

    print(f"\nFinal corpus: {len(corpus)} shlokas saved to {OUT_PATH}")

    chapters = sorted(set(int(r["chapter"]) for r in corpus))
    for ch in chapters:
        verses = [r for r in corpus if int(r["chapter"]) == ch]
        print(f"  Chapter {ch:2d}: {len(verses):3d} verses")


if __name__ == "__main__":
    main()