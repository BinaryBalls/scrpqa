"""
api/routes/diagnostics.py
--------------------------
GET /diagnostics/{query_id} — retrieve full pipeline trace for a query.
"""

import json
import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from api.models import DiagnosticsResponse, VerseResult, RAGASScores
from api.database import get_db, get_query_log

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/diagnostics/{query_id}", response_model=DiagnosticsResponse)
def get_diagnostics(query_id: str, db: Session = Depends(get_db)):
    """
    Return full pipeline diagnostics for a previous query by ID.
    Includes retrieved verses, RAGAS scores, ARR trace, and token usage.
    """
    log = get_query_log(db, query_id)
    if not log:
        raise HTTPException(status_code=404, detail=f"Query ID '{query_id}' not found.")

    # Deserialize stored verse data
    raw_verses = json.loads(log.retrieved_verses or "[]")
    verse_results = [
        VerseResult(
            verse_id=v.get("verse_id", ""),
            chapter=v.get("chapter", 0),
            verse=v.get("verse", 0),
            sanskrit_raw=v.get("sanskrit_raw", ""),
            iast=v.get("iast", ""),
            english_gloss=v.get("english_gloss", ""),
            similarity_score=v.get("similarity_score", 0.0),
            rerank_score=v.get("rerank_score"),
        )
        for v in raw_verses
    ]

    return DiagnosticsResponse(
        query_id=log.query_id,
        query=log.query,
        answer=log.answer,
        retrieved_verses=verse_results,
        ragas_scores=RAGASScores(
            faithfulness=log.faithfulness or 0.0,
            answer_relevancy=log.answer_relevancy,
            context_recall=log.context_recall,
        ),
        arr_triggered=log.arr_triggered or False,
        arr_expanded_k=log.arr_expanded_k or 0,
        passes=log.passes or 1,
        prompt_tokens=log.prompt_tokens or 0,
        completion_tokens=log.completion_tokens or 0,
        latency_ms=log.latency_ms or 0,
        timestamp=log.timestamp,
    )
