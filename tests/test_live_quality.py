"""
Live RAG regression test: runs the REAL pipeline on a golden question set and
fails if answer quality drops.

It calls Groq and loads the embedding models, so it is skipped unless:
  - GROQ_API_KEY is set (environment or .env), and
  - the ChromaDB index has been built (python embed/chroma_index.py)

Run it with:
    pytest -m live -s                    # check scores against floors + baseline
    pytest -m live -s --update-baseline  # also save this run as the new baseline

Per-question results are written to tests/reports/last_run.json.
"""
import json
import os
import time
from pathlib import Path

import pytest

import quality_gate as gate

pytestmark = pytest.mark.live

TESTS_DIR = Path(__file__).parent
GOLDEN = json.loads((TESTS_DIR / "golden_questions.json").read_text(encoding="utf-8"))
BASELINE_PATH = TESTS_DIR / "baseline.json"
REPORT_PATH = TESTS_DIR / "reports" / "last_run.json"

# Pause between questions so a free Groq key does not hit its per-minute limit.
DELAY_SECONDS = float(os.getenv("SCRPQA_LIVE_DELAY", "2"))


@pytest.fixture(scope="module", autouse=True)
def live_environment():
    from dotenv import load_dotenv

    load_dotenv()
    if not os.getenv("GROQ_API_KEY"):
        pytest.skip("GROQ_API_KEY is not set (add it to .env or the environment)")
    pytest.importorskip("chromadb")
    pytest.importorskip("sentence_transformers")

    from embed.chroma_index import index_stats

    if not index_stats().get("english_collection"):
        pytest.skip("ChromaDB index is empty. Build it first: python embed/chroma_index.py")


@pytest.fixture(scope="module")
def live_results(request):
    from eval.adaptive_retrieval import run_pipeline
    from eval.ragas_scorer import score_answer_relevancy

    rows = []
    for index, item in enumerate(GOLDEN["in_scope"]):
        if index:
            time.sleep(DELAY_SECONDS)
        result = run_pipeline(item["question"], use_arr=True, top_k=5)
        relevancy = score_answer_relevancy(item["question"], result["answer"])
        retrieved_chapters = {v["chapter"] for v in result["retrieved_verses"]}
        rows.append({
            "id": item["id"],
            "question": item["question"],
            "faithfulness": result["faithfulness_score"],
            "answer_relevancy": relevancy,
            "hit": bool(retrieved_chapters & set(item["expected_chapters"])),
            "retrieved_chapters": sorted(retrieved_chapters),
            "expected_chapters": item["expected_chapters"],
            "cited_count": len(result["cited_verses"]),
            "arr_triggered": result["arr_triggered"],
        })

    summary = gate.summarize(rows)

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(
        json.dumps({"summary": summary, "rows": rows}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    _print_report(summary, rows)

    if request.config.getoption("--update-baseline"):
        gate.save_baseline(BASELINE_PATH, summary, model=os.getenv("LLM_MODEL", "llama-3.3-70b-versatile"))
        print(f"\nBaseline saved to {BASELINE_PATH}")

    return summary, rows


def _print_report(summary: dict, rows: list[dict]) -> None:
    print("\n\nSCRPQA live quality run")
    print(f"{'id':<6} {'faith':>6} {'relev':>6} {'hit':>4} {'cites':>5} {'arr':>4}")
    for r in rows:
        print(
            f"{r['id']:<6} {r['faithfulness']:>6.2f} {r['answer_relevancy']:>6.2f} "
            f"{'yes' if r['hit'] else 'NO':>4} {r['cited_count']:>5} {'yes' if r['arr_triggered'] else '-':>4}"
        )
    print(
        f"\nMEAN   faithfulness={summary['faithfulness']:.3f}  "
        f"answer_relevancy={summary['answer_relevancy']:.3f}  "
        f"retrieval_hit_rate={summary['retrieval_hit_rate']:.2f}  "
        f"citation_rate={summary['citation_rate']:.2f}  (n={summary['n']})"
    )


def test_scores_stay_above_the_quality_floors(live_results):
    summary, rows = live_results
    failures = gate.find_floor_failures(summary, gate.floors_from_env())

    weakest = sorted(rows, key=lambda r: r["faithfulness"])[:3]
    hint = "; ".join(f"{r['id']} faithfulness={r['faithfulness']:.2f}" for r in weakest)
    assert not failures, "Quality below floor:\n  " + "\n  ".join(failures) + f"\nWeakest questions: {hint}"


def test_scores_have_not_regressed_since_the_baseline(live_results):
    summary, _ = live_results
    baseline = gate.load_baseline(BASELINE_PATH)
    if baseline is None:
        pytest.skip("No baseline yet. Run: pytest -m live -s --update-baseline  (then commit tests/baseline.json)")

    problems = gate.find_regressions(summary, baseline)
    assert not problems, "Regression against baseline:\n  " + "\n  ".join(problems)


def test_out_of_scope_questions_are_refused_not_answered():
    """The system prompt says to admit when the verses cannot answer. Check that it does."""
    from eval.adaptive_retrieval import run_pipeline

    for item in GOLDEN["out_of_scope"]:
        time.sleep(DELAY_SECONDS)
        result = run_pipeline(item["question"], use_arr=False, top_k=5)
        assert "sufficient information" in result["answer"].lower(), (
            f"{item['id']} was answered instead of refused: {result['answer'][:200]!r}"
        )
