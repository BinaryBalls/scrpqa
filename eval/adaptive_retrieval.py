"""
eval/adaptive_retrieval.py
---------------------------
Adaptive Re-Retrieval (ARR) module.

ARR is the feedback loop that monitors RAGAS faithfulness at inference time
and triggers a second, wider retrieval pass when quality falls below threshold.

This module exposes the ARR logic separately from llm_generator.py so it can
be called independently (e.g., for ablation experiments that toggle ARR on/off).

SDS Reference: Module 5 (ARR), Figure 4 pipeline diagram.
"""

import os
import logging

logger = logging.getLogger(__name__)

ARR_FAITHFULNESS_THRESHOLD = float(os.getenv("ARR_FAITHFULNESS_THRESHOLD", "0.70"))
INITIAL_TOP_K = int(os.getenv("INITIAL_TOP_K", "5"))
ARR_EXPANDED_TOP_K = int(os.getenv("ARR_EXPANDED_TOP_K", "10"))


def run_pipeline(query: str, use_arr: bool = True, top_k: int = INITIAL_TOP_K) -> dict:
    """
    Full SCRPQA pipeline with optional ARR.

    Used by:
      - FastAPI /query endpoint
      - Ablation study (use_arr=True vs use_arr=False)

    Args:
        query: User's natural language question.
        use_arr: If False, skip ARR even if faithfulness is low (ablation baseline).
        top_k: Initial retrieval count.

    Returns:
        Full result dict with answer, verses, scores, ARR metadata.
    """
    from retrieval.crossencoder import retrieve_and_rerank
    from generation.llm_generator import generate_answer
    from eval.ragas_scorer import score_faithfulness

    # --- Pass 1 ---
    logger.info(f"[ARR] Pass 1: retrieving top-{top_k} verses")
    verses = retrieve_and_rerank(query, top_k=top_k, fetch_k=top_k * 2)
    result = generate_answer(query, verses)

    faith_score = score_faithfulness(
        query=query,
        answer=result["answer"],
        contexts=[v["english_gloss"] for v in verses],
    )
    logger.info(f"[ARR] Pass 1 faithfulness: {faith_score:.3f}")

    arr_triggered = False
    arr_expanded_k = 0
    pass_number = 1

    # --- ARR Pass 2 ---
    if use_arr and faith_score < ARR_FAITHFULNESS_THRESHOLD:
        logger.info(
            f"[ARR] Faithfulness {faith_score:.3f} < threshold {ARR_FAITHFULNESS_THRESHOLD}. "
            f"Triggering re-retrieval with top-{ARR_EXPANDED_TOP_K}."
        )
        arr_triggered = True
        arr_expanded_k = ARR_EXPANDED_TOP_K
        pass_number = 2

        verses = retrieve_and_rerank(
            query,
            top_k=ARR_EXPANDED_TOP_K,
            fetch_k=ARR_EXPANDED_TOP_K * 2,
        )
        result = generate_answer(query, verses)

        faith_score = score_faithfulness(
            query=query,
            answer=result["answer"],
            contexts=[v["english_gloss"] for v in verses],
        )
        logger.info(f"[ARR] Pass 2 faithfulness: {faith_score:.3f}")

    return {
        "query": query,
        "answer": result["answer"],
        "cited_verses": result["cited_verses"],
        "retrieved_verses": verses,
        "faithfulness_score": faith_score,
        "arr_triggered": arr_triggered,
        "arr_expanded_k": arr_expanded_k,
        "passes": pass_number,
        "prompt_tokens": result["prompt_tokens"],
        "completion_tokens": result["completion_tokens"],
    }
