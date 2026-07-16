"""
api/routes/notes.py
--------------------
User notes endpoints — add personal reflections on shlokas.

Routes:
  POST   /notes              — create a note
  GET    /notes/{user_email} — get all notes for a user
  DELETE /notes/{note_id}    — delete a note
"""

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import Column, String, Text, DateTime
from sqlalchemy.orm import Session
from pydantic import BaseModel

from api.database import get_db, Base, engine

router = APIRouter()


# ── Model ────────────────────────────────────────────────────────────────────

class UserNote(Base):
    __tablename__ = "user_notes"

    note_id    = Column(String, primary_key=True, index=True)
    user_email = Column(String, index=True, nullable=False)
    user_name  = Column(String, nullable=False)
    verse_id   = Column(String, nullable=False)
    chapter    = Column(String, nullable=False)
    verse      = Column(String, nullable=False)
    sanskrit   = Column(Text, nullable=True)
    english    = Column(Text, nullable=True)
    note_text  = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


# Create table if not exists
Base.metadata.create_all(bind=engine)


# ── Schemas ──────────────────────────────────────────────────────────────────

class NoteCreate(BaseModel):
    user_email: str
    user_name:  str
    verse_id:   str
    chapter:    int
    verse:      int
    sanskrit:   str = ""
    english:    str = ""
    note_text:  str


class NoteResponse(BaseModel):
    note_id:    str
    user_email: str
    user_name:  str
    verse_id:   str
    chapter:    int
    verse:      int
    sanskrit:   str
    english:    str
    note_text:  str
    created_at: datetime

    class Config:
        from_attributes = True


# ── Routes ───────────────────────────────────────────────────────────────────

@router.post("/notes", response_model=NoteResponse)
def create_note(note: NoteCreate, db: Session = Depends(get_db)):
    """Save a personal note on a shloka."""
    if not note.note_text.strip():
        raise HTTPException(status_code=400, detail="Note text cannot be empty.")

    db_note = UserNote(
        note_id    = str(uuid.uuid4()),
        user_email = note.user_email,
        user_name  = note.user_name,
        verse_id   = note.verse_id,
        chapter    = str(note.chapter),
        verse      = str(note.verse),
        sanskrit   = note.sanskrit,
        english    = note.english,
        note_text  = note.note_text.strip(),
        created_at = datetime.now(timezone.utc),
    )
    db.add(db_note)
    db.commit()
    db.refresh(db_note)
    return db_note


@router.get("/notes/{user_email}", response_model=list[NoteResponse])
def get_notes(user_email: str, db: Session = Depends(get_db)):
    """Get all notes for a user."""
    notes = (
        db.query(UserNote)
        .filter(UserNote.user_email == user_email)
        .order_by(UserNote.created_at.desc())
        .all()
    )
    return notes


@router.delete("/notes/{note_id}")
def delete_note(note_id: str, db: Session = Depends(get_db)):
    """Delete a note by ID."""
    note = db.query(UserNote).filter(UserNote.note_id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found.")
    db.delete(note)
    db.commit()
    return {"deleted": note_id}