"""
api/database.py
---------------
SQLite + SQLAlchemy setup for query logging.

Stores every query with its response, scores, and diagnostics
so they can be retrieved later via the /diagnostics endpoint.
"""

import os
import json
from datetime import datetime
from sqlalchemy import create_engine, Column, String, Float, Integer, Boolean, DateTime, Text
from sqlalchemy.orm import declarative_base, sessionmaker, Session

DB_PATH = os.getenv("SQLITE_DB_PATH", "./scrpqa.db")
DATABASE_URL = f"sqlite:///{DB_PATH}"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class QueryLog(Base):
    __tablename__ = "query_logs"

    query_id = Column(String, primary_key=True, index=True)
    query = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    cited_verses = Column(Text)          # JSON list of verse_ids
    retrieved_verses = Column(Text)      # JSON list of verse dicts
    faithfulness = Column(Float, default=0.0)
    answer_relevancy = Column(Float, nullable=True)
    context_recall = Column(Float, nullable=True)
    arr_triggered = Column(Boolean, default=False)
    arr_expanded_k = Column(Integer, default=0)
    passes = Column(Integer, default=1)
    prompt_tokens = Column(Integer, default=0)
    completion_tokens = Column(Integer, default=0)
    latency_ms = Column(Integer, default=0)
    timestamp = Column(DateTime, default=datetime.utcnow)


def create_tables():
    Base.metadata.create_all(bind=engine)


def get_db():
    """FastAPI dependency for DB session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def log_query(db: Session, data: dict) -> QueryLog:
    """Persist a query result to the database."""
    record = QueryLog(
        query_id=data["query_id"],
        query=data["query"],
        answer=data["answer"],
        cited_verses=json.dumps(data.get("cited_verses", [])),
        retrieved_verses=json.dumps(data.get("retrieved_verses_raw", [])),
        faithfulness=data.get("faithfulness_score", 0.0),
        answer_relevancy=data.get("answer_relevancy", None),
        context_recall=data.get("context_recall", None),
        arr_triggered=data.get("arr_triggered", False),
        arr_expanded_k=data.get("arr_expanded_k", 0),
        passes=data.get("passes", 1),
        prompt_tokens=data.get("prompt_tokens", 0),
        completion_tokens=data.get("completion_tokens", 0),
        latency_ms=data.get("latency_ms", 0),
        timestamp=data.get("timestamp", datetime.utcnow()),
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def get_query_log(db: Session, query_id: str) -> QueryLog | None:
    return db.query(QueryLog).filter(QueryLog.query_id == query_id).first()


def get_all_logs(db: Session) -> list[QueryLog]:
    return db.query(QueryLog).order_by(QueryLog.timestamp.desc()).all()
