"""
retrieval/crossencoder.py
--------------------------
Stage 2 Retrieval: Cross-encoder reranking.

Takes the merged candidate list from the bi-encoder and reranks using
ms-marco-MiniLM-L-6-v2, a fast cross-encoder trained on passage ranking.

SDS Reference: Module 3 (SRR), Stage 2.
"""

import logging
from sentence_transformers import CrossEncoder

logger = logging.getLogger(__name__)

CROSS_ENCODER_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"
_cross_encoder = None


def get_cross_encoder() -> CrossEncoder:
    """Lazy-load cross-encoder model (singleton)."""
    global _cross_encoder
    if _cross_encoder is None:
        logger.info(f"Loading cross-encoder: {CROSS_ENCODER_MODEL}...")
        _cross_encoder = CrossEncoder(CROSS_ENCODER_MODEL, max_length=512)
        logger.info("Cross-encoder loaded.")
    return _cross_encoder


def rerank(query: str, candidates: list[dict], top_k: int = 5) -> list[dict]:
    """
    Rerank candidate shlokas using the cross-encoder.

    Each (query, passage) pair is scored jointly by the cross-encoder,
    producing more accurate relevance scores than bi-encoder cosine similarity.

    Args:
        query: The original user query.
        candidates: List of candidate dicts from bi-encoder retrieval.
        top_k: Number of top results to return after reranking.

    Returns:
        List of top_k candidate dicts, sorted by cross-encoder score,
        with 'rerank_score' added to each dict.
    """
    if not candidates:
        return []

    cross_encoder = get_cross_encoder()

    # Build (query, passage) pairs using English gloss for cross-encoder
    # The cross-encoder works best with natural language, not raw Sanskrit tokens
    pairs = [
        [query, f"{c['english_gloss']} {c.get('iast', '')}"]
        for c in candidates
    ]

    scores = cross_encoder.predict(pairs)

    # Attach scores and sort
    for candidate, score in zip(candidates, scores):
        candidate["rerank_score"] = float(score)

    reranked = sorted(candidates, key=lambda x: x["rerank_score"], reverse=True)
    return reranked[:top_k]


def retrieve_and_rerank(query: str, top_k: int = 5, fetch_k: int = 10) -> list[dict]:
    """
    Full two-stage retrieval pipeline.

    Args:
        query: User query.
        top_k: Final number of shlokas to return.
        fetch_k: Number of candidates to fetch from bi-encoder before reranking.

    Returns:
        Top-k reranked shlokas with both similarity_score and rerank_score.
    """
    from retrieval.biencoder import retrieve

    # Stage 1: Bi-encoder retrieval
    candidates = retrieve(query, top_k=fetch_k)

    # Stage 2: Cross-encoder reranking
    reranked = rerank(query, candidates, top_k=top_k)

    return reranked


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    query = "What does the Gita say about the eternal nature of the soul?"
    results = retrieve_and_rerank(query, top_k=5, fetch_k=10)
    print(f"\nTop {len(results)} reranked results:\n")
    for i, r in enumerate(results):
        print(f"{i+1}. {r['verse_id']} | rerank={r['rerank_score']:.4f} | sim={r['similarity_score']:.4f}")
        print(f"   {r['english_gloss'][:120]}...")
