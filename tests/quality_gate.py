"""
Pure helpers for the live RAG quality test.

No network and no models in here, so the logic can be unit tested
(see test_quality_gate.py) even when the live test itself is skipped.
"""
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean

# Metrics tracked for regressions. All are "higher is better", in [0, 1].
METRICS = ("faithfulness", "answer_relevancy", "retrieval_hit_rate", "citation_rate")

# Starting floors. Faithfulness matches the repo's own ARR threshold (0.70).
# Tune the rest after the first real run, or override with env vars,
# e.g. SCRPQA_FLOOR_FAITHFULNESS=0.8
DEFAULT_FLOORS = {
    "faithfulness": 0.70,
    "answer_relevancy": 0.70,
    "retrieval_hit_rate": 0.75,
    "citation_rate": 0.80,
}

# The judge is an LLM, so scores wobble a little between runs.
DEFAULT_TOLERANCE = 0.05


def summarize(rows: list[dict]) -> dict:
    """
    rows: one dict per golden question with
          faithfulness, answer_relevancy, hit (bool), cited_count (int).
    """
    if not rows:
        raise ValueError("no results to summarize")
    n = len(rows)
    return {
        "n": n,
        "faithfulness": mean(r["faithfulness"] for r in rows),
        "answer_relevancy": mean(r["answer_relevancy"] for r in rows),
        "retrieval_hit_rate": sum(1 for r in rows if r["hit"]) / n,
        "citation_rate": sum(1 for r in rows if r["cited_count"] > 0) / n,
    }


def floors_from_env(env=None) -> dict:
    env = os.environ if env is None else env
    floors = dict(DEFAULT_FLOORS)
    for metric in floors:
        raw = env.get(f"SCRPQA_FLOOR_{metric.upper()}")
        if raw:
            floors[metric] = float(raw)
    return floors


def find_floor_failures(summary: dict, floors: dict) -> list[str]:
    return [
        f"{metric}: {summary[metric]:.3f} is below the floor of {floor:.2f}"
        for metric, floor in floors.items()
        if summary[metric] < floor
    ]


def find_regressions(summary: dict, baseline: dict, tolerance: float = DEFAULT_TOLERANCE) -> list[str]:
    problems = []
    for metric in METRICS:
        if metric not in baseline:
            continue
        if summary[metric] < baseline[metric] - tolerance:
            problems.append(
                f"{metric}: {summary[metric]:.3f} dropped below baseline "
                f"{baseline[metric]:.3f} (tolerance {tolerance:.2f})"
            )
    return problems


def save_baseline(path: Path, summary: dict, model: str) -> None:
    data = {
        **{metric: round(summary[metric], 4) for metric in METRICS},
        "n": summary["n"],
        "model": model,
        "recorded_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    Path(path).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def load_baseline(path: Path) -> dict | None:
    path = Path(path)
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))
