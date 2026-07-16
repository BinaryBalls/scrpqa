"""
eval/ragas_scorer.py
---------------------
Faithfulness and relevancy scoring using Groq LLaMA instead of OpenAI.

RAGAS by default requires OpenAI. This module reimplements the same
metrics using Groq's LLaMA 3.3 70B so no OpenAI key is needed.

Faithfulness: Are all claims in the answer supported by the context?
Answer Relevancy: Does the answer address the question?
"""

import os
import logging

logger = logging.getLogger(__name__)

FAITHFULNESS_PROMPT = """You are an evaluation assistant. Your task is to check if an answer is faithful to the given context.

CONTEXT:
{context}

QUESTION:
{question}

ANSWER:
{answer}

Instructions:
- Read each claim in the ANSWER.
- Check if it is directly supported by the CONTEXT.
- Return a score between 0.0 and 1.0 where:
  - 1.0 = every claim is fully supported by the context
  - 0.0 = no claims are supported by the context
  - 0.5 = about half the claims are supported

Respond with ONLY a number between 0.0 and 1.0. Nothing else."""

RELEVANCY_PROMPT = """You are an evaluation assistant. Score how well the answer addresses the question.

QUESTION:
{question}

ANSWER:
{answer}

Instructions:
- Score between 0.0 and 1.0 where:
  - 1.0 = answer directly and completely addresses the question
  - 0.0 = answer is completely irrelevant to the question
  - 0.5 = answer partially addresses the question

Respond with ONLY a number between 0.0 and 1.0. Nothing else."""


def _call_groq(prompt: str) -> float:
    """Call Groq API and parse a float score from the response."""
    try:
        from groq import Groq
        client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        response = client.chat.completions.create(
            model=os.getenv("LLM_MODEL", "llama-3.3-70b-versatile"),
            messages=[{"role": "user", "content": prompt}],
            max_tokens=10,
            temperature=0.0,
        )
        text = response.choices[0].message.content.strip()
        return max(0.0, min(1.0, float(text)))
    except Exception as e:
        logger.error(f"Groq scoring call failed: {e}")
        return 0.0


def score_faithfulness(query: str, answer: str, contexts: list[str]) -> float:
    """
    Score faithfulness — are all answer claims supported by the retrieved context?

    Args:
        query: The user question.
        answer: The generated answer.
        contexts: List of retrieved passage strings.

    Returns:
        Faithfulness score in [0, 1].
    """
    try:
        context_text = "\n\n".join(contexts)
        prompt = FAITHFULNESS_PROMPT.format(
            context=context_text,
            question=query,
            answer=answer,
        )
        score = _call_groq(prompt)
        logger.info(f"Faithfulness score: {score:.3f}")
        return score
    except Exception as e:
        logger.error(f"Faithfulness scoring failed: {e}")
        return 0.5  # neutral fallback — don't trigger ARR unnecessarily


def score_answer_relevancy(query: str, answer: str) -> float:
    """
    Score answer relevancy — does the answer address the question?

    Args:
        query: The user question.
        answer: The generated answer.

    Returns:
        Relevancy score in [0, 1].
    """
    try:
        prompt = RELEVANCY_PROMPT.format(question=query, answer=answer)
        score = _call_groq(prompt)
        logger.info(f"Answer relevancy score: {score:.3f}")
        return score
    except Exception as e:
        logger.error(f"Relevancy scoring failed: {e}")
        return 0.5


def score_all_metrics(
    query: str,
    answer: str,
    contexts: list[str],
    ground_truth: str = "",
) -> dict:
    """
    Compute faithfulness and answer relevancy scores.

    Args:
        query: The user question.
        answer: The generated answer.
        contexts: Retrieved context passages.
        ground_truth: Not used (kept for API compatibility).

    Returns:
        Dict with faithfulness and answer_relevancy scores.
    """
    faithfulness = score_faithfulness(query, answer, contexts)
    relevancy = score_answer_relevancy(query, answer)
    return {
        "faithfulness": faithfulness,
        "answer_relevancy": relevancy,
        "context_recall": None,
    }


def batch_evaluate(eval_dataset: list[dict]) -> dict:
    """
    Run evaluation on a list of Q&A instances.

    Args:
        eval_dataset: List of dicts with question, answer, contexts, ground_truth.

    Returns:
        Dict with mean scores across all instances.
    """
    results = []
    for i, item in enumerate(eval_dataset):
        logger.info(f"Evaluating {i+1}/{len(eval_dataset)}: {item.get('id','?')}")
        scores = score_all_metrics(
            query=item["question"],
            answer=item["answer"],
            contexts=item.get("contexts", []),
            ground_truth=item.get("ground_truth", ""),
        )
        results.append({**item, **scores})

    n = len(results)
    if not n:
        return {"error": "No results"}

    return {
        "mean_faithfulness": sum(r["faithfulness"] for r in results) / n,
        "mean_answer_relevancy": sum(r["answer_relevancy"] for r in results) / n,
        "mean_context_recall": None,
        "n_samples": n,
        "raw": results,
    }