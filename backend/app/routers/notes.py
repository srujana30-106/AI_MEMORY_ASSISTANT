"""
API router for notes (Module 1: Personal Key Notes Memory Assistant).
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.schemas.note import NoteCreate, NoteResponse, NoteQuery, NoteContextQuery
from app.agents.memory_agent import MemoryAgent
from app.models.note import Note

router = APIRouter(prefix="/api/notes", tags=["notes"])
memory_agent = MemoryAgent()


@router.post("/", response_model=NoteResponse, status_code=201)
async def create_note(note: NoteCreate, db: Session = Depends(get_db)):
    """Create a new note. Date fields are auto-populated from current timestamp if not provided."""
    from datetime import datetime
    now = datetime.now()
    
    # Auto-populate date fields if not provided
    day = note.day or now.strftime("%A")
    date = note.date or now.day
    month = note.month or now.strftime("%B")
    year = note.year or now.year
    
    result = memory_agent._save_note(
        db,
        note.content,
        day,
        date,
        month,
        year
    )
    
    if not result.get("saved"):
        raise HTTPException(status_code=400, detail="Failed to save note")
    
    saved_note = db.query(Note).filter(Note.id == result["note_id"]).first()
    return saved_note


@router.get("/", response_model=List[NoteResponse])
async def get_notes(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all notes (paginated)."""
    notes = db.query(Note).offset(skip).limit(limit).all()
    return notes


@router.get("/{note_id}", response_model=NoteResponse)
async def get_note(note_id: int, db: Session = Depends(get_db)):
    """Get a specific note by ID."""
    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    return note


@router.post("/search", response_model=List[NoteResponse])
async def search_notes(query: NoteQuery, db: Session = Depends(get_db)):
    """Semantic search for notes."""
    notes = memory_agent._search_notes(
        db,
        query.query,
        query.day,
        query.date,
        query.month,
        query.year
    )
    return notes.get("notes", [])


@router.post("/query")
async def query_notes(
    user_query: str = Query(..., description="Natural language query about notes"),
    day: Optional[str] = Query(None, description="Filter by day of week"),
    date: Optional[int] = Query(None, description="Filter by day of month (1-31)"),
    month: Optional[str] = Query(None, description="Filter by month name"),
    year: Optional[int] = Query(None, description="Filter by year"),
    db: Session = Depends(get_db)
):
    """Query notes using natural language (agent-based)."""
    result = memory_agent.process_query(db, user_query)
    return result


@router.post("/{note_id}/ask")
async def ask_about_note(
    note_id: int,
    question: str = Query(..., description="Question about the note"),
    db: Session = Depends(get_db)
):
    """Ask a question about a specific note (with relevance gating)."""
    result = memory_agent._answer_note_question(db, note_id, question)
    return result


@router.delete("/{note_id}", status_code=204)
async def delete_note(note_id: int, db: Session = Depends(get_db)):
    """Delete a note."""
    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    db.delete(note)
    db.commit()
    return None

