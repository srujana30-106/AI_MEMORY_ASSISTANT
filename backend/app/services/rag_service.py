"""
RAG (Retrieval-Augmented Generation) service for semantic search and question answering.
"""
from sqlalchemy.orm import Session
from sqlalchemy import text
from openai import OpenAI
from app.config import settings
from app.models.note import Note
from app.services.embedding_service import EmbeddingService
from app.services.relevance_gate import RelevanceGate
from typing import List, Dict, Any
import json


class RAGService:
    """Service for RAG pipeline: retrieval, relevance gating, and generation."""
    
    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.relevance_gate = RelevanceGate()
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL
    
    def semantic_search(
        self,
        db: Session,
        query: str,
        day: str = None,
        date: int = None,
        month: str = None,
        year: int = None,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Perform semantic search on notes using vector similarity.
        Returns list of relevant notes with similarity scores.
        """
        # Generate embedding for query
        query_embedding = self.embedding_service.generate_embedding(query)
        
        # Convert embedding to string format for pgvector
        embedding_str = '[' + ','.join(map(str, query_embedding)) + ']'
        
        # Build SQL query with filters
        sql = """
        SELECT id, content, created_at, day, date, month, year,
               1 - (embedding <=> CAST(:query_embedding AS vector)) as similarity
        FROM notes
        WHERE embedding IS NOT NULL
        """
        params = {"query_embedding": embedding_str}
        
        # Add filters
        if day:
            sql += " AND day = :day"
            params["day"] = day
        if date:
            sql += " AND date = :date"
            params["date"] = date
        if month:
            sql += " AND month = :month"
            params["month"] = month
        if year:
            sql += " AND year = :year"
            params["year"] = year
        
        sql += " ORDER BY similarity DESC LIMIT :limit"
        params["limit"] = limit
        
        # Execute query
        result = db.execute(text(sql), params)
        rows = result.fetchall()
        
        # Format results
        notes = []
        for row in rows:
            if row.similarity >= settings.SIMILARITY_THRESHOLD:
                notes.append({
                    "id": row.id,
                    "content": row.content,
                    "created_at": row.created_at.isoformat() if row.created_at else None,
                    "day": row.day,
                    "date": row.date,
                    "month": row.month,
                    "year": row.year,
                    "similarity": float(row.similarity)
                })
        
        return notes
    
    def answer_question_about_note(
        self,
        db: Session,
        note_id: int,
        question: str
    ) -> Dict[str, Any]:
        """
        Answer a question about a specific note using RAG pipeline.
        Includes relevance gating before answering.
        """
        # Retrieve the note
        note = db.query(Note).filter(Note.id == note_id).first()
        if not note:
            return {
                "error": "Note not found",
                "answer": None,
                "relevant": False
            }
        
        # Relevance gating
        relevance_check = self.relevance_gate.check_relevance(note.content, question)
        
        if not relevance_check["relevant"]:
            return {
                "answer": "This question is not related to the saved note. If you want, we can explore this topic separately.",
                "relevant": False,
                "reasoning": relevance_check["reasoning"],
                "note_id": note_id
            }
        
        # Generate answer using RAG
        prompt = f"""You are a helpful assistant answering questions about a saved note.

Saved Note Content:
"{note.content}"

User Question: "{question}"

Instructions:
- Answer the question based ONLY on the information in the saved note.
- Be clear, detailed, and helpful.
- If the note doesn't contain enough information to fully answer, say so.
- Do not make up information that isn't in the note.
- Be conversational and natural in your response."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that answers questions based on provided context."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7
            )
            
            answer = response.choices[0].message.content
            
            return {
                "answer": answer,
                "relevant": True,
                "note_id": note_id,
                "note_content": note.content
            }
        except Exception as e:
            return {
                "error": f"Failed to generate answer: {str(e)}",
                "answer": None,
                "relevant": False
            }

