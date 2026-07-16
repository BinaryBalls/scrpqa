"""
generation/llm_generator.py
----------------------------
Groq API wrapper for LLaMA 3.3 70B answer generation.

Handles:
  - Single-pass generation from retrieved context
  - Adaptive Re-Retrieval (ARR) loop when RAGAS faithfulness < threshold
  - Token usage tracking for diagnostics

SDS Reference: Module 4 (LLG) + Module 5 (ARR).
"""

import os
import logging
from groq import Groq
from generation.prompt_templates import build_user_prompt, SYSTEM_PROMPT

logger = logging.getLogger(__name__)

LLM_MODEL = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")
LLM_MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "1024"))
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.1"))
ARR_FAITHFULNESS_THRESHOLD = float(os.getenv("ARR_FAITHFULNESS_THRESHOLD", "0.70"))

_client = None


def get_groq_client() -> Groq:
    global _client
    if _client is None:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise EnvironmentError("GROQ_API_KEY not set in environment.")
        _client = Groq(api_key=api_key)
    return _client


def generate_answer(query: str, retrieved_verses: list[dict]) -> dict:
    """
    Generate a grounded answer from retrieved shlokas.

    Args:
        query: User's natural language question.
        retrieved_verses: Top-K reranked verse dicts from retrieval pipeline.

    Returns:
        Dict with keys:
          - answer (str): Generated answer text
          - cited_verses (list[str]): Verse IDs referenced
          - prompt_tokens (int)
          - completion_tokens (int)
    """
    client = get_groq_client()
    user_prompt = build_user_prompt(query, retrieved_verses)

    response = client.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        max_tokens=LLM_MAX_TOKENS,
        temperature=LLM_TEMPERATURE,
    )

    answer_text = response.choices[0].message.content.strip()
    usage = response.usage

    cited = _extract_cited_verses(answer_text, retrieved_verses)

    return {
        "answer": answer_text,
        "cited_verses": cited,
        "prompt_tokens": usage.prompt_tokens,
        "completion_tokens": usage.completion_tokens,
    }


def _extract_cited_verses(answer: str, verses: list[dict]) -> list[str]:
    """Extract which verse_ids were cited in the answer."""
    cited = []
    for v in verses:
        ch, vs = v["chapter"], v["verse"]
        markers = [
            f"BG {ch}:{vs}",
            f"BG{ch}:{vs}",
            f"{ch}:{vs}",
            v["verse_id"],
        ]
        if any(m in answer for m in markers):
            cited.append(v["verse_id"])
    return cited


def generate_with_arr(query: str, top_k: int = 5) -> dict:
    """
    Full pipeline: retrieve → generate → ARR if needed.

    Adaptive Re-Retrieval (ARR):
      If RAGAS faithfulness score < threshold, expand retrieval to top-10
      and regenerate. At most one retry.

    Args:
        query: User's question.
        top_k: Initial number of verses to retrieve.

    Returns:
        Dict with keys:
          - answer, cited_verses, prompt_tokens, completion_tokens
          - retrieved_verses (list[dict]): Final verse set used
          - faithfulness_score (float)
          - arr_triggered (bool): Whether ARR was invoked
          - arr_expanded_k (int): top_k used in ARR pass (0 if not triggered)
    """
    from retrieval.crossencoder import retrieve_and_rerank
    from eval.ragas_scorer import score_faithfulness

    ARR_EXPANDED_TOP_K = int(os.getenv("ARR_EXPANDED_TOP_K", "10"))

    # --- Pass 1 ---
    verses = retrieve_and_rerank(query, top_k=top_k, fetch_k=top_k * 2)
    result = generate_answer(query, verses)

    # Score faithfulness
    faith_score = score_faithfulness(
        query=query,
        answer=result["answer"],
        contexts=[v["english_gloss"] for v in verses],
    )

    arr_triggered = False
    arr_expanded_k = 0

    # --- ARR: Pass 2 if faithfulness too low ---
    if faith_score < ARR_FAITHFULNESS_THRESHOLD:
        logger.info(
            f"ARR triggered. Faithfulness={faith_score:.3f} < "
            f"threshold={ARR_FAITHFULNESS_THRESHOLD}. "
            f"Expanding to top-{ARR_EXPANDED_TOP_K}."
        )
        arr_triggered = True
        arr_expanded_k = ARR_EXPANDED_TOP_K

        verses = retrieve_and_rerank(query, top_k=ARR_EXPANDED_TOP_K, fetch_k=ARR_EXPANDED_TOP_K * 2)
        result = generate_answer(query, verses)

        faith_score = score_faithfulness(
            query=query,
            answer=result["answer"],
            contexts=[v["english_gloss"] for v in verses],
        )
        logger.info(f"ARR pass 2 faithfulness: {faith_score:.3f}")

    return {
        **result,
        "retrieved_verses": verses,
        "faithfulness_score": faith_score,
        "arr_triggered": arr_triggered,
        "arr_expanded_k": arr_expanded_k,
    }


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    logging.basicConfig(level=logging.INFO)

    q = "What does the Gita say about performing duty without attachment to results?"
    out = generate_with_arr(q)
    print(f"\nAnswer:\n{out['answer']}")
    print(f"\nFaithfulness: {out['faithfulness_score']:.3f}")
    print(f"ARR triggered: {out['arr_triggered']}")
    print(f"Cited: {out['cited_verses']}")
