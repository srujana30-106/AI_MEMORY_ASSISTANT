"""
Todo model for daily task management.
"""
from sqlalchemy import Column, Integer, String, Boolean, Date, func
from app.database import Base
from datetime import date


class Todo(Base):
    """Model for storing daily to-do tasks."""
    
    __tablename__ = "todos"
    
    id = Column(Integer, primary_key=True, index=True)
    task = Column(String, nullable=False)
    completed = Column(Boolean, default=False, nullable=False)
    task_date = Column(Date, default=func.current_date(), nullable=False, index=True)
    created_at = Column(Date, default=func.current_date(), nullable=False)
    
    def to_dict(self):
        """Convert todo to dictionary."""
        return {
            "id": self.id,
            "task": self.task,
            "completed": self.completed,
            "task_date": self.task_date.isoformat() if self.task_date else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


