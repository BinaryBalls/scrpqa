"""Unit tests for the scoring helpers behind the live RAG test (no network needed)."""
import pytest

import quality_gate as gate


def row(faithfulness=0.9, answer_relevancy=0.8, hit=True, cited_count=2):
    return {
        "faithfulness": faithfulness,
        "answer_relevancy": answer_relevancy,
        "hit": hit,
        "cited_count": cited_count,
    }


def test_summarize_computes_means_and_rates():
    rows = [
        row(faithfulness=1.0, answer_relevancy=0.6, hit=True, cited_count=3),
        row(faithfulness=0.5, answer_relevancy=0.8, hit=False, cited_count=0),
        row(faithfulness=0.9, answer_relevancy=1.0, hit=True, cited_count=1),
        row(faithfulness=0.6, answer_relevancy=0.6, hit=True, cited_count=0),
    ]
    summary = gate.summarize(rows)
    assert summary["n"] == 4
    assert summary["faithfulness"] == pytest.approx(0.75)
    assert summary["answer_relevancy"] == pytest.approx(0.75)
    assert summary["retrieval_hit_rate"] == pytest.approx(0.75)
    assert summary["citation_rate"] == pytest.approx(0.5)


def test_summarize_rejects_empty_input():
    with pytest.raises(ValueError):
        gate.summarize([])


def test_floor_failures_name_the_metric_that_is_too_low():
    summary = gate.summarize([row(faithfulness=0.4, answer_relevancy=0.95)])
    failures = gate.find_floor_failures(summary, gate.DEFAULT_FLOORS)
    assert len(failures) == 1
    assert failures[0].startswith("faithfulness")


def test_floor_is_inclusive():
    summary = {"n": 1, "faithfulness": 0.70, "answer_relevancy": 0.70,
               "retrieval_hit_rate": 0.75, "citation_rate": 0.80}
    assert gate.find_floor_failures(summary, gate.DEFAULT_FLOORS) == []


def test_floors_can_be_overridden_from_env():
    floors = gate.floors_from_env({"SCRPQA_FLOOR_FAITHFULNESS": "0.85"})
    assert floors["faithfulness"] == 0.85
    assert floors["answer_relevancy"] == gate.DEFAULT_FLOORS["answer_relevancy"]


def test_regression_inside_tolerance_is_allowed():
    baseline = {"faithfulness": 0.90}
    summary = {"faithfulness": 0.86}
    assert gate.find_regressions(summary, baseline, tolerance=0.05) == []


def test_regression_beyond_tolerance_is_reported():
    baseline = {"faithfulness": 0.90, "answer_relevancy": 0.80}
    summary = {"faithfulness": 0.80, "answer_relevancy": 0.80}
    problems = gate.find_regressions(summary, baseline, tolerance=0.05)
    assert len(problems) == 1
    assert "faithfulness" in problems[0]


def test_improvement_is_never_a_regression():
    baseline = {"faithfulness": 0.70}
    summary = {"faithfulness": 0.95}
    assert gate.find_regressions(summary, baseline) == []


def test_baseline_round_trip(tmp_path):
    path = tmp_path / "baseline.json"
    summary = gate.summarize([row(faithfulness=0.8), row(faithfulness=1.0)])
    gate.save_baseline(path, summary, model="llama-3.3-70b-versatile")

    loaded = gate.load_baseline(path)
    assert loaded["faithfulness"] == pytest.approx(0.9)
    assert loaded["n"] == 2
    assert loaded["model"] == "llama-3.3-70b-versatile"


def test_missing_baseline_returns_none(tmp_path):
    assert gate.load_baseline(tmp_path / "nope.json") is None
