"""
embed/chroma_index.py
---------------------
ChromaDB Dual-Layer Indexing.

Builds and manages two ChromaDB collections per SDS Section 6.2.2:
  - 'gita_sanskrit': embeddings of Sanskrit preprocessed tokens per shloka
  - 'gita_english': embeddings of English glosses per shloka

Both collections share the same verse metadata, enabling merged retrieval
by verse_id.

Run standalone to build the full index:
    python embed/chroma_index.py
"""

import os
import json
import logging
from pathlib import Path

import chromadb
from chromadb.config import Settings

from snp.compound_decomp import preprocess_verse
from embed.labse_encoder import encode_corpus_batch

logger = logging.getLogger(__name__)

CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", "./chroma_db")
CORPUS_PATH = Path("data/gita_corpus.json")

SK_COLLECTION = "gita_sanskrit"
EN_COLLECTION = "gita_english"


def get_chroma_client() -> chromadb.Client:
    """Return a persistent ChromaDB client."""
    return chromadb.PersistentClient(path=CHROMA_DB_PATH)


def get_collections(client: chromadb.Client) -> tuple:
    """Get or create both ChromaDB collections."""
    sk_col = client.get_or_create_collection(
        name=SK_COLLECTION,
        metadata={"hnsw:space": "cosine"},
    )
    en_col = client.get_or_create_collection(
        name=EN_COLLECTION,
        metadata={"hnsw:space": "cosine"},
    )
    return sk_col, en_col


def build_index(corpus_path: Path = CORPUS_PATH, batch_size: int = 50) -> None:
    """
    Build the dual-layer ChromaDB index from the corpus JSON.

    Steps:
      1. Load corpus
      2. Run SNP preprocessing (sandhi split + compound decomp) on every shloka
      3. Encode Sanskrit tokens and English glosses with LaBSE
      4. Upsert into ChromaDB with full metadata

    Args:
        corpus_path: Path to gita_corpus.json
        batch_size: Records to process per batch
    """
    if not corpus_path.exists():
        raise FileNotFoundError(
            f"Corpus not found at {corpus_path}. "
            "Run data/prepare_corpus.py and data/chunk_verses.py first."
        )

    with open(corpus_path, encoding="utf-8") as f:
        corpus = json.load(f)

    logger.info(f"Loaded {len(corpus)} shlokas from corpus.")

    # Step 1: Run SNP preprocessing and populate sanskrit_tokens
    logger.info("Running Sanskrit NLP preprocessing...")
    preprocessed = []
    for rec in corpus:
        tokens = preprocess_verse(rec["sanskrit_raw"])
        if not tokens:
            # Fallback: use IAST transliteration if Devanagari preprocessing fails
            tokens = rec.get("iast", "").split()
        rec["sanskrit_tokens"] = tokens
        preprocessed.append(rec)
        if len(preprocessed) % 50 == 0:
            logger.info(f"  Preprocessed {len(preprocessed)}/{len(corpus)} shlokas")

    # Save back with tokens populated
    with open(corpus_path, "w", encoding="utf-8") as f:
        json.dump(preprocessed, f, ensure_ascii=False, indent=2)
    logger.info("Updated corpus with sanskrit_tokens.")

    # Deduplicate by verse_id before indexing
    seen = {}
    for r in preprocessed:
        seen[r["verse_id"]] = r
    preprocessed = sorted(seen.values(), key=lambda r: (r["chapter"], r["verse"]))

    # Step 2: Encode and index in batches
    client = get_chroma_client()
    sk_col, en_col = get_collections(client)

    for start in range(0, len(preprocessed), batch_size):
        batch = preprocessed[start:start + batch_size]
        logger.info(f"Encoding batch {start}–{start + len(batch) - 1}...")

        sk_embeddings, en_embeddings = encode_corpus_batch(batch, batch_size=batch_size)

        ids = [r["verse_id"] for r in batch]
        metadatas = [
            {
                "chapter": r["chapter"],
                "verse": r["verse"],
                "verse_id": r["verse_id"],
                "sanskrit_raw": r["sanskrit_raw"],
                "iast": r.get("iast", ""),
                "english_gloss": r["english_gloss"],
                "sanskrit_tokens_str": " ".join(r["sanskrit_tokens"]),
            }
            for r in batch
        ]

        # Upsert into Sanskrit collection
        sk_col.upsert(
            ids=ids,
            embeddings=[e.tolist() for e in sk_embeddings],
            metadatas=metadatas,
        )

        # Upsert into English collection
        en_col.upsert(
            ids=ids,
            embeddings=[e.tolist() for e in en_embeddings],
            metadatas=metadatas,
        )

    logger.info(
        f"Index built. "
        f"Sanskrit collection: {sk_col.count()} docs. "
        f"English collection: {en_col.count()} docs."
    )


def index_stats() -> dict:
    """Return current index statistics."""
    client = get_chroma_client()
    sk_col, en_col = get_collections(client)
    return {
        "sanskrit_collection": sk_col.count(),
        "english_collection": en_col.count(),
    }


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    build_index()
    stats = index_stats()
    print(f"\nIndex stats: {stats}")
