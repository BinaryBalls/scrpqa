"""
Tests for the Adaptive Re-Retrieval (ARR) logic in eval/adaptive_retrieval.py.

Retrieval, generation and faithfulness scoring are faked so we can check the
decision itself: when does the second, wider pass happen, and what comes back.
"""
import pytest

import eval.adaptive_retrieval as arr
from helpers import install_stub_module, make_verse


@pytest.fixture
def harness(monkeypatch):
    """
    Wire run_pipeline to fakes. Faithfulness scores are consumed one per call:
    set `harness.faithfulness = [pass1_score, pass2_score]`.
    """

    class Harness:
        def __init__(self):
            self.faithfulness = [0.9]
            self.retrieve_calls = []
            self.generate_calls = 0
            self.scored_contexts = []

    h = Harness()

    # The module reads these from the environment when it is imported,
    # so pin them to keep the tests independent of anyone's .env file.
    monkeypatch.setattr(arr, "ARR_FAITHFULNESS_THRESHOLD", 0.70)
    monkeypatch.setattr(arr, "ARR_EXPANDED_TOP_K", 10)

    def retrieve_and_rerank(query, top_k, fetch_k):
        h.retrieve_calls.append({"top_k": top_k, "fetch_k": fetch_k})
        return [make_verse(2, n, f"gloss {n}") for n in range(1, top_k + 1)]

    def generate_answer(query, verses):
        h.generate_calls += 1
        return {
            "answer": f"answer from pass {h.generate_calls}",
            "cited_verses": [verses[0]["verse_id"]],
            "prompt_tokens": 10,
            "completion_tokens": 5,
        }

    def score_faithfulness(query, answer, contexts):
        h.scored_contexts.append(contexts)
        index = min(len(h.scored_contexts) - 1, len(h.faithfulness) - 1)
        return h.faithfulness[index]

    install_stub_module(monkeypatch, "retrieval.crossencoder", retrieve_and_rerank=retrieve_and_rerank)
    install_stub_module(monkeypatch, "generation.llm_generator", generate_answer=generate_answer)
    monkeypatch.setattr("eval.ragas_scorer.score_faithfulness", score_faithfulness)
    return h


def test_good_answer_does_not_trigger_arr(harness):
    harness.faithfulness = [0.92]

    result = arr.run_pipeline("what is duty?", use_arr=True, top_k=5)

    assert result["arr_triggered"] is False
    assert result["arr_expanded_k"] == 0
    assert result["passes"] == 1
    assert len(harness.retrieve_calls) == 1
    assert harness.generate_calls == 1


def test_low_faithfulness_triggers_a_wider_second_pass(harness):
    harness.faithfulness = [0.40, 0.85]

    result = arr.run_pipeline("what is duty?", use_arr=True, top_k=5)

    assert result["arr_triggered"] is True
    assert result["arr_expanded_k"] == 10
    assert result["passes"] == 2
    assert [c["top_k"] for c in harness.retrieve_calls] == [5, 10]
    assert [c["fetch_k"] for c in harness.retrieve_calls] == [10, 20]


def test_second_pass_answer_and_score_replace_the_first(harness):
    harness.faithfulness = [0.40, 0.85]

    result = arr.run_pipeline("what is duty?", use_arr=True, top_k=5)

    assert result["answer"] == "answer from pass 2"
    assert result["faithfulness_score"] == pytest.approx(0.85)
    assert len(result["retrieved_verses"]) == 10


def test_arr_runs_at_most_once_even_if_the_second_pass_is_still_poor(harness):
    harness.faithfulness = [0.30, 0.20]

    result = arr.run_pipeline("what is duty?", use_arr=True, top_k=5)

    assert result["passes"] == 2
    assert len(harness.retrieve_calls) == 2
    assert harness.generate_calls == 2
    assert result["faithfulness_score"] == pytest.approx(0.20)


def test_arr_can_be_switched_off_for_the_ablation_baseline(harness):
    harness.faithfulness = [0.10]

    result = arr.run_pipeline("what is duty?", use_arr=False, top_k=5)

    assert result["arr_triggered"] is False
    assert result["passes"] == 1
    assert len(harness.retrieve_calls) == 1
    assert result["faithfulness_score"] == pytest.approx(0.10)


def test_score_exactly_at_the_threshold_does_not_trigger_arr(harness):
    harness.faithfulness = [0.70]
    result = arr.run_pipeline("what is duty?", use_arr=True, top_k=5)
    assert result["arr_triggered"] is False


def test_score_just_under_the_threshold_triggers_arr(harness):
    harness.faithfulness = [0.699, 0.9]
    result = arr.run_pipeline("what is duty?", use_arr=True, top_k=5)
    assert result["arr_triggered"] is True


def test_faithfulness_is_judged_against_the_retrieved_glosses(harness):
    harness.faithfulness = [0.9]

    arr.run_pipeline("what is duty?", use_arr=True, top_k=3)

    assert harness.scored_contexts[0] == ["gloss 1", "gloss 2", "gloss 3"]


def test_token_usage_and_citations_are_passed_through(harness):
    result = arr.run_pipeline("what is duty?", use_arr=True, top_k=5)

    assert result["prompt_tokens"] == 10
    assert result["completion_tokens"] == 5
    assert result["cited_verses"] == ["BG_CH2_V1"]
    assert result["query"] == "what is duty?"
