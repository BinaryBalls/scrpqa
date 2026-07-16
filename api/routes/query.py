"""
api/routes/query.py
--------------------
POST /query — main endpoint for the SCRPQA pipeline.
"""

import uuid
import time
import logging
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from api.models import QueryRequest, QueryResponse, VerseResult, RAGASScores
from api.database import get_db, log_query

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/query", response_model=QueryResponse)
def run_query(request: QueryRequest, db: Session = Depends(get_db)):
    """
    Execute the full SCRPQA pipeline for a philosophical query.

    Pipeline:
      SNP preprocessing → LaBSE embedding → dual-index retrieval
      → cross-encoder reranking → LLaMA 3.3 70B generation
      → RAGAS faithfulness scoring → ARR if needed
    """
    from eval.adaptive_retrieval import run_pipeline
    from eval.ragas_scorer import score_answer_relevancy

    query_id = str(uuid.uuid4())
    start_ms = time.time()

    try:
        result = run_pipeline(
            query=request.query,
            use_arr=request.use_arr,
            top_k=request.top_k,
        )
    except Exception as e:
        logger.error(f"Pipeline error for query '{request.query}': {e}")
        raise HTTPException(status_code=500, detail=f"Pipeline error: {str(e)}")

    latency_ms = int((time.time() - start_ms) * 1000)
    timestamp = datetime.now(timezone.utc)

    # Build VerseResult list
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
        for v in result["retrieved_verses"]
    ]

    # Compute answer relevancy
    answer_relevancy = score_answer_relevancy(
        query=request.query,
        answer=result["answer"],
    )

    ragas = RAGASScores(
        faithfulness=result["faithfulness_score"],
        answer_relevancy=answer_relevancy,
    )

    # Persist to DB
    log_query(db, {
        "query_id": query_id,
        "query": request.query,
        "answer": result["answer"],
        "cited_verses": result["cited_verses"],
        "retrieved_verses_raw": [
            {k: v[k] for k in ["verse_id", "chapter", "verse", "english_gloss"] if k in v}
            for v in result["retrieved_verses"]
        ],
        "faithfulness_score": result["faithfulness_score"],
        "answer_relevancy": answer_relevancy,
        "arr_triggered": result["arr_triggered"],
        "arr_expanded_k": result["arr_expanded_k"],
        "passes": result["passes"],
        "prompt_tokens": result["prompt_tokens"],
        "completion_tokens": result["completion_tokens"],
        "latency_ms": latency_ms,
        "timestamp": timestamp,
    })

    return QueryResponse(
        query_id=query_id,
        query=request.query,
        answer=result["answer"],
        cited_verses=result["cited_verses"],
        retrieved_verses=verse_results,
        ragas_scores=ragas,
        arr_triggered=result["arr_triggered"],
        arr_expanded_k=result["arr_expanded_k"],
        passes=result["passes"],
        prompt_tokens=result["prompt_tokens"],
        completion_tokens=result["completion_tokens"],
        latency_ms=latency_ms,
        timestamp=timestamp,
    )