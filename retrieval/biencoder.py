"""
retrieval/biencoder.py
----------------------
Stage 1 Retrieval: Bi-encoder semantic search against ChromaDB.

Queries both Sanskrit and English collections, merges results,
deduplicates by verse_id, and returns top-K candidates for reranking.

SDS Reference: Module 3 (SRR), Stage 1.
"""

import os
import logging
from typing import Any

from embed.labse_encoder import encode_query
from embed.chroma_index import get_chroma_client, get_collections

logger = logging.getLogger(__name__)

INITIAL_TOP_K = int(os.getenv("INITIAL_TOP_K", "5"))
ARR_EXPANDED_TOP_K = int(os.getenv("ARR_EXPANDED_TOP_K", "10"))


def retrieve(query: str, top_k: int = INITIAL_TOP_K) -> list[dict]:
    """
    Bi-encoder retrieval from dual-index ChromaDB.

    Pipeline:
      1. Encode query with LaBSE
      2. Query both Sanskrit and English collections for top_k * 2 candidates
      3. Merge results, deduplicate by verse_id
      4. Sort by max similarity score across both collections
      5. Return top_k candidates

    Args:
        query: English natural language query.
        top_k: Number of final candidates to return.

    Returns:
        List of dicts with keys: verse_id, chapter, verse, sanskrit_raw,
        iast, english_gloss, sanskrit_tokens_str, similarity_score, source.
    """
    query_vec = encode_query(query).tolist()

    client = get_chroma_client()
    sk_col, en_col = get_collections(client)

    # Fetch more candidates than needed; reranker will prune
    fetch_k = min(top_k * 2, 20)

    sk_results = sk_col.query(
        query_embeddings=[query_vec],
        n_results=fetch_k,
        include=["metadatas", "distances"],
    )

    en_results = en_col.query(
        query_embeddings=[query_vec],
        n_results=fetch_k,
        include=["metadatas", "distances"],
    )

    # Merge and deduplicate
    verse_scores: dict[str, dict] = {}

    for meta, dist in zip(sk_results["metadatas"][0], sk_results["distances"][0]):
        verse_id = meta["verse_id"]
        # ChromaDB cosine distance: similarity = 1 - distance
        sim = 1.0 - dist
        if verse_id not in verse_scores or verse_scores[verse_id]["similarity_score"] < sim:
            verse_scores[verse_id] = {**meta, "similarity_score": sim, "source": "sanskrit"}

    for meta, dist in zip(en_results["metadatas"][0], en_results["distances"][0]):
        verse_id = meta["verse_id"]
        sim = 1.0 - dist
        if verse_id not in verse_scores:
            verse_scores[verse_id] = {**meta, "similarity_score": sim, "source": "english"}
        elif verse_scores[verse_id]["similarity_score"] < sim:
            verse_scores[verse_id]["similarity_score"] = sim
            verse_scores[verse_id]["source"] = "english"

    # Sort by similarity descending
    ranked = sorted(verse_scores.values(), key=lambda x: x["similarity_score"], reverse=True)
    return ranked[:top_k]


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    query = "What does the Gita say about performing duty without attachment?"
    results = retrieve(query, top_k=5)
    print(f"\nTop {len(results)} results for: '{query}'\n")
    for i, r in enumerate(results):
        print(f"{i+1}. {r['verse_id']} (sim={r['similarity_score']:.4f})")
        print(f"   {r['english_gloss'][:100]}...")
