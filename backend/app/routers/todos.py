"""
API router for todos (Module 2: Daily To-Do & Forgetfulness Assistant).
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date
from app.database import get_db
from app.schemas.todo import TodoCreate, TodoResponse, TodoUpdate
from app.agents.todo_agent import TodoAgent
from app.models.todo import Todo

router = APIRouter(prefix="/api/todos", tags=["todos"])
todo_agent = TodoAgent()


@router.post("/", response_model=TodoResponse, status_code=201)
async def create_todo(todo: TodoCreate, db: Session = Depends(get_db)):
    """Create a new todo."""
    result = todo_agent._add_task(
        db,
        todo.task,
        todo.task_date.isoformat() if todo.task_date else None
    )
    
    if not result.get("added"):
        raise HTTPException(status_code=400, detail="Failed to add task")
    
    saved_todo = db.query(Todo).filter(Todo.id == result["task_id"]).first()
    return saved_todo


@router.get("/", response_model=List[TodoResponse])
async def get_todos(
    task_date: str = None,
    db: Session = Depends(get_db)
):
    """Get todos for a specific date (defaults to today)."""
    if task_date:
        target_date = date.fromisoformat(task_date)
    else:
        target_date = date.today()
    
    todos = db.query(Todo).filter(Todo.task_date == target_date).all()
    return todos


@router.get("/pending", response_model=List[TodoResponse])
async def get_pending_todos(
    task_date: str = None,
    db: Session = Depends(get_db)
):
    """Get pending (incomplete) todos for a specific date."""
    if task_date:
        target_date = date.fromisoformat(task_date)
    else:
        target_date = date.today()
    
    todos = db.query(Todo).filter(
        Todo.task_date == target_date,
        Todo.completed == False
    ).all()
    return todos


@router.get("/{todo_id}", response_model=TodoResponse)
async def get_todo(todo_id: int, db: Session = Depends(get_db)):
    """Get a specific todo by ID."""
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todo


@router.put("/{todo_id}", response_model=TodoResponse)
async def update_todo(
    todo_id: int,
    todo_update: TodoUpdate,
    db: Session = Depends(get_db)
):
    """Update a todo."""
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    
    if todo_update.task is not None:
        todo.task = todo_update.task
    if todo_update.completed is not None:
        todo.completed = todo_update.completed
    if todo_update.task_date is not None:
        todo.task_date = todo_update.task_date
    
    db.commit()
    db.refresh(todo)
    return todo


@router.post("/query")
async def query_todos(
    user_query: str = Query(..., description="Natural language query about tasks"),
    db: Session = Depends(get_db)
):
    """Query todos using natural language (agent-based)."""
    result = todo_agent.process_query(db, user_query)
    return result


@router.delete("/{todo_id}", status_code=204)
async def delete_todo(todo_id: int, db: Session = Depends(get_db)):
    """Delete a todo."""
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    db.delete(todo)
    db.commit()
    return None

