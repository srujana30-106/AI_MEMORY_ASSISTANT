"""
Pydantic schemas for Note API.
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class NoteCreate(BaseModel):
    """Schema for creating a new note."""
    content: str = Field(..., min_length=1, max_length=5000)
    day: Optional[str] = None
    date: Optional[int] = Field(None, ge=1, le=31)
    month: Optional[str] = None
    year: Optional[int] = Field(None, ge=2000, le=2100)


class NoteResponse(BaseModel):
    """Schema for note response."""
    id: int
    content: str
    created_at: datetime
    day: Optional[str] = None
    date: Optional[int] = None
    month: Optional[str] = None
    year: Optional[int] = None
    
    class Config:
        from_attributes = True


class NoteQuery(BaseModel):
    """Schema for querying notes."""
    query: str = Field(..., min_length=1)
    day: Optional[str] = None
    date: Optional[int] = Field(None, ge=1, le=31)
    month: Optional[str] = None
    year: Optional[int] = Field(None, ge=2000, le=2100)
    limit: int = Field(5, ge=1, le=20)


class NoteContextQuery(BaseModel):
    """Schema for asking questions about a specific note."""
    note_id: int
    question: str = Field(..., min_length=1)


