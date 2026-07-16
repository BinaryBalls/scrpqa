"""
api/models.py
-------------
Pydantic request and response models for the SCRPQA FastAPI backend.
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


# ── Request Models ──────────────────────────────────────────────

class QueryRequest(BaseModel):
    query: str = Field(..., min_length=5, max_length=500, description="Philosophical question about the Bhagavad Gita")
    top_k: int = Field(default=5, ge=1, le=15, description="Number of verses to retrieve")
    use_arr: bool = Field(default=True, description="Enable Adaptive Re-Retrieval")


# ── Shared Sub-models ───────────────────────────────────────────

class VerseResult(BaseModel):
    verse_id: str
    chapter: int
    verse: int
    sanskrit_raw: str
    iast: str
    english_gloss: str
    similarity_score: float
    rerank_score: Optional[float] = None


class RAGASScores(BaseModel):
    faithfulness: float
    answer_relevancy: Optional[float] = None
    context_recall: Optional[float] = None


# ── Response Models ─────────────────────────────────────────────

class QueryResponse(BaseModel):
    query_id: str
    query: str
    answer: str
    cited_verses: list[str]
    retrieved_verses: list[VerseResult]
    ragas_scores: RAGASScores
    arr_triggered: bool
    arr_expanded_k: int
    passes: int
    prompt_tokens: int
    completion_tokens: int
    latency_ms: int
    timestamp: datetime


class DiagnosticsResponse(BaseModel):
    query_id: str
    query: str
    answer: str
    retrieved_verses: list[VerseResult]
    ragas_scores: RAGASScores
    arr_triggered: bool
    arr_expanded_k: int
    passes: int
    prompt_tokens: int
    completion_tokens: int
    latency_ms: int
    timestamp: datetime


class EvaluationResponse(BaseModel):
    n_queries_evaluated: int
    mean_faithfulness: float
    mean_answer_relevancy: float
    mean_context_recall: float
    arr_trigger_rate: float
    mean_latency_ms: float


class HealthResponse(BaseModel):
    status: str
    index_stats: dict
    model: str
