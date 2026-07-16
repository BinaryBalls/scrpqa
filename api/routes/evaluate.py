"""
api/routes/evaluate.py
-----------------------
GET /evaluate — run RAGAS batch evaluation on stored query logs.
"""

import logging
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from api.models import EvaluationResponse
from api.database import get_db, get_all_logs

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/evaluate", response_model=EvaluationResponse)
def evaluate(db: Session = Depends(get_db)):
    """
    Compute aggregate RAGAS metrics across all logged queries.
    Returns mean faithfulness, relevancy, recall, and ARR trigger rate.
    """
    logs = get_all_logs(db)
    if not logs:
        return EvaluationResponse(
            n_queries_evaluated=0,
            mean_faithfulness=0.0,
            mean_answer_relevancy=0.0,
            mean_context_recall=0.0,
            arr_trigger_rate=0.0,
            mean_latency_ms=0.0,
        )

    n = len(logs)
    mean_faith = sum(l.faithfulness or 0.0 for l in logs) / n
    mean_rel = sum(l.answer_relevancy or 0.0 for l in logs) / n
    mean_recall = sum(l.context_recall or 0.0 for l in logs) / n
    arr_rate = sum(1 for l in logs if l.arr_triggered) / n
    mean_lat = sum(l.latency_ms or 0 for l in logs) / n

    return EvaluationResponse(
        n_queries_evaluated=n,
        mean_faithfulness=round(mean_faith, 4),
        mean_answer_relevancy=round(mean_rel, 4),
        mean_context_recall=round(mean_recall, 4),
        arr_trigger_rate=round(arr_rate, 4),
        mean_latency_ms=round(mean_lat, 1),
    )
