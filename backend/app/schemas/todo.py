"""
Pydantic schemas for Todo API.
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import date


class TodoCreate(BaseModel):
    """Schema for creating a new todo."""
    task: str = Field(..., min_length=1, max_length=500)
    task_date: Optional[date] = None  # Defaults to today if not provided


class TodoResponse(BaseModel):
    """Schema for todo response."""
    id: int
    task: str
    completed: bool
    task_date: date
    created_at: date
    
    class Config:
        from_attributes = True


class TodoUpdate(BaseModel):
    """Schema for updating a todo."""
    task: Optional[str] = Field(None, min_length=1, max_length=500)
    completed: Optional[bool] = None
    task_date: Optional[date] = None


