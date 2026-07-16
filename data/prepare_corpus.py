"""
prepare_corpus.py - Fixed for actual CSV column format
CSV columns: S.No., Title, Chapter, Verse, Sanskrit Anuvad, Hindi Anuvad, Enlgish Translation
"""
import json, csv, io, re, requests
from pathlib import Path

OUTPUT_PATH = Path(__file__).parent / "gita_corpus_raw.json"
CSV_URL = "https://huggingface.co/datasets/Henil1/Sans-eng/resolve/main/bhagavad-gita.csv"

def extract_number(value):
    match = re.search(r'\d+', str(value))
    return int(match.group()) if match else 0

def main():
    print(f"Downloading from: {CSV_URL}")
    resp = requests.get(CSV_URL, timeout=30)
    resp.raise_for_status()
    print(f"Downloaded {len(resp.content)/1024:.1f} KB")

    text = resp.content.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))

    corpus = []
    for row in reader:
        chapter = extract_number(row.get("Chapter", ""))
        verse   = extract_number(row.get("Verse", ""))
        if not chapter or not verse:
            continue
        corpus.append({
            "verse_id":        f"BG_CH{chapter:02d}_V{verse:02d}",
            "chapter":         chapter,
            "verse":           verse,
            "sanskrit_raw":    row.get("Sanskrit Anuvad", "").strip(),
            "iast":            "",
            "english_gloss":   row.get("Enlgish Translation", "").strip(),
            "sanskrit_tokens": [],
            "embedding_sk":    None,
            "embedding_en":    None,
        })

    corpus.sort(key=lambda r: (r["chapter"], r["verse"]))
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(corpus, f, ensure_ascii=False, indent=2)

    print(f"\nDone: {len(corpus)} verses saved to {OUTPUT_PATH}")
    for ch in sorted(set(r["chapter"] for r in corpus)):
        count = sum(1 for r in corpus if r["chapter"] == ch)
        print(f"  Chapter {ch:2d}: {count} verses")

if __name__ == "__main__":
    main()