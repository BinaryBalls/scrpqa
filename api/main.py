"""
api/main.py
-----------
SCRPQA FastAPI application entry point.

Run:
    uvicorn api.main:app --reload --port 8000

Docs:
    http://localhost:8000/docs
"""

import os
import logging
from contextlib import asynccontextmanager
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.database import create_tables
from api.routes.query import router as query_router
from api.routes.evaluate import router as evaluate_router
from api.routes.diagnostics import router as diagnostics_router
from api.routes.notes import router as notes_router
from api.routes.recommendations import router as recommendations_router
from api.models import HealthResponse


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("SCRPQA starting up...")
    create_tables()
    logger.info("Database tables ready.")
    yield
    logger.info("SCRPQA shutting down.")


app = FastAPI(
    title="SCRPQA — Sanskrit Compound Resolver & Philosophical QA",
    description=(
        "RAG-based AI system for Sanskrit-grounded Bhagavad Gita querying "
        "with Sanskrit NLP preprocessing, LaBSE embeddings, ChromaDB dual-index, "
        "cross-encoder reranking, Groq LLaMA 3.3 70B generation, and RAGAS-based ARR."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(query_router, tags=["Query"])
app.include_router(evaluate_router, tags=["Evaluation"])
app.include_router(diagnostics_router, tags=["Diagnostics"])
app.include_router(notes_router, tags=["Notes"])
app.include_router(recommendations_router, tags=["Recommendations"])


@app.get("/health", response_model=HealthResponse, tags=["Health"])
def health():
    from embed.chroma_index import index_stats
    stats = index_stats()
    return HealthResponse(
        status="ok",
        index_stats=stats,
        model=os.getenv("LLM_MODEL", "llama-3.3-70b-versatile"),
    )