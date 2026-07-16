"""
experiments/ablation.py
------------------------
Ablation study comparing three system configurations:

  Config A — Baseline English RAG (no Sanskrit preprocessing, no ARR)
  Config B — Sanskrit RAG (SNP + dual-index, no ARR)
  Config C — Full SCRPQA (SNP + dual-index + ARR)

Evaluates each config on the 75-query eval dataset using RAGAS metrics.
Outputs results to experiments/ablation_results.json.

Run: python experiments/ablation.py
"""

import json
import logging
import time
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

RESULTS_PATH = Path("experiments/ablation_results.json")


def run_config(
    queries: list[dict],
    use_snp: bool,
    use_arr: bool,
    config_name: str,
) -> list[dict]:
    """
    Run a single ablation configuration across all queries.

    Args:
        queries: List of eval dataset records.
        use_snp: Whether to use Sanskrit NLP preprocessing.
        use_arr: Whether to use Adaptive Re-Retrieval.
        config_name: Label for this configuration.

    Returns:
        List of per-query result dicts.
    """
    from eval.adaptive_retrieval import run_pipeline
    from eval.ragas_scorer import score_all_metrics

    results = []
    total = len(queries)

    for i, q in enumerate(queries):
        logger.info(f"[{config_name}] Query {i+1}/{total}: {q['id']}")
        start = time.time()

        try:
            pipeline_result = run_pipeline(
                query=q["question"],
                use_arr=use_arr,
                top_k=5,
            )

            ragas_scores = score_all_metrics(
                query=q["question"],
                answer=pipeline_result["answer"],
                contexts=[v["english_gloss"] for v in pipeline_result["retrieved_verses"]],
                ground_truth=q.get("ground_truth", ""),
            )

            results.append({
                "query_id": q["id"],
                "question": q["question"],
                "config": config_name,
                "answer": pipeline_result["answer"],
                "faithfulness": ragas_scores["faithfulness"],
                "answer_relevancy": ragas_scores["answer_relevancy"],
                "context_recall": ragas_scores.get("context_recall", None),
                "arr_triggered": pipeline_result.get("arr_triggered", False),
                "passes": pipeline_result.get("passes", 1),
                "latency_sec": round(time.time() - start, 2),
                "cited_verses": pipeline_result["cited_verses"],
            })

        except Exception as e:
            logger.error(f"[{config_name}] Error on {q['id']}: {e}")
            results.append({
                "query_id": q["id"],
                "question": q["question"],
                "config": config_name,
                "error": str(e),
                "faithfulness": 0.0,
                "answer_relevancy": 0.0,
                "context_recall": 0.0,
                "latency_sec": round(time.time() - start, 2),
            })

    return results


def compute_summary(results: list[dict]) -> dict:
    """Compute mean metrics across all query results."""
    valid = [r for r in results if "error" not in r]
    if not valid:
        return {"error": "No valid results"}

    def mean(key):
        vals = [r[key] for r in valid if r.get(key) is not None]
        return round(sum(vals) / len(vals), 4) if vals else 0.0

    arr_count = sum(1 for r in valid if r.get("arr_triggered"))

    return {
        "n_total": len(results),
        "n_valid": len(valid),
        "n_errors": len(results) - len(valid),
        "mean_faithfulness": mean("faithfulness"),
        "mean_answer_relevancy": mean("answer_relevancy"),
        "mean_context_recall": mean("context_recall"),
        "mean_latency_sec": mean("latency_sec"),
        "arr_trigger_count": arr_count,
        "arr_trigger_rate": round(arr_count / len(valid), 4) if valid else 0.0,
    }


def main():
    from eval.dataset_builder import load_dataset

    queries = load_dataset()
    logger.info(f"Loaded {len(queries)} eval queries.")

    all_results = {}
    summaries = {}

    configs = [
        {"name": "A_baseline_english_rag", "use_snp": False, "use_arr": False},
        {"name": "B_sanskrit_rag_no_arr",  "use_snp": True,  "use_arr": False},
        {"name": "C_full_scrpqa_with_arr", "use_snp": True,  "use_arr": True},
    ]

    for cfg in configs:
        logger.info(f"\n{'='*60}")
        logger.info(f"Running config: {cfg['name']}")
        logger.info(f"{'='*60}")

        results = run_config(
            queries=queries,
            use_snp=cfg["use_snp"],
            use_arr=cfg["use_arr"],
            config_name=cfg["name"],
        )
        summary = compute_summary(results)

        all_results[cfg["name"]] = results
        summaries[cfg["name"]] = summary

        logger.info(f"Config {cfg['name']} summary: {summary}")

    output = {
        "summaries": summaries,
        "per_query_results": all_results,
    }

    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(RESULTS_PATH, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    logger.info(f"\nAblation results saved to {RESULTS_PATH}")

    # Print comparison table
    print("\n" + "="*70)
    print(f"{'Config':<35} {'Faith':>8} {'Rel':>8} {'Recall':>8} {'Lat(s)':>8}")
    print("="*70)
    for name, s in summaries.items():
        print(
            f"{name:<35} "
            f"{s.get('mean_faithfulness', 0):.4f}   "
            f"{s.get('mean_answer_relevancy', 0):.4f}   "
            f"{s.get('mean_context_recall', 0):.4f}   "
            f"{s.get('mean_latency_sec', 0):.2f}"
        )
    print("="*70)


if __name__ == "__main__":
    main()
