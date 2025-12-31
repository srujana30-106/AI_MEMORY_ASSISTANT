"""
Note model for storing key notes with vector embeddings.
"""
from sqlalchemy import Column, Integer, String, DateTime, func
from pgvector.sqlalchemy import Vector
from app.database import Base
from datetime import datetime


class Note(Base):
    """Model for storing personal key notes with semantic search capability."""
    
    __tablename__ = "notes"
    
    id = Column(Integer, primary_key=True, index=True)
    content = Column(String, nullable=False, index=True)
    created_at = Column(DateTime, default=func.now(), nullable=False)
    day = Column(String, nullable=True)  # e.g., "Monday"
    date = Column(Integer, nullable=True)  # Day of month
    month = Column(String, nullable=True)  # e.g., "January"
    year = Column(Integer, nullable=True)
    
    # Vector embedding for semantic search (1536 dimensions for OpenAI embeddings)
    embedding = Column(Vector(1536), nullable=True)
    
    def to_dict(self):
        """Convert note to dictionary."""
        return {
            "id": self.id,
            "content": self.content,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "day": self.day,
            "date": self.date,
            "month": self.month,
            "year": self.year,
        }


