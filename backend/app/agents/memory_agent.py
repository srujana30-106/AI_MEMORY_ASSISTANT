"""
Memory Agent: Handles key notes memory operations with function calling.
"""
from sqlalchemy.orm import Session
from openai import OpenAI
from app.config import settings
from app.models.note import Note
from app.services.rag_service import RAGService
from app.services.embedding_service import EmbeddingService
from typing import Dict, Any, List
from datetime import datetime


class MemoryAgent:
    """Agent for managing personal key notes with semantic search and RAG."""
    
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL
        self.rag_service = RAGService()
        self.embedding_service = EmbeddingService()
        self.functions = self._define_functions()
    
    def _define_functions(self) -> List[Dict[str, Any]]:
        """Define available functions for the agent."""
        return [
            {
                "type": "function",
                "function": {
                    "name": "search_notes",
                    "description": "Search for notes using semantic similarity. Use this when user asks about previously saved notes or mentions something they might have saved.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "The search query to find relevant notes"
                            },
                            "day": {
                                "type": "string",
                                "description": "Filter by day of week (e.g., Monday, Tuesday)"
                            },
                            "date": {
                                "type": "integer",
                                "description": "Filter by day of month (1-31)"
                            },
                            "month": {
                                "type": "string",
                                "description": "Filter by month (e.g., January, February)"
                            },
                            "year": {
                                "type": "integer",
                                "description": "Filter by year (e.g., 2024)"
                            }
                        },
                        "required": ["query"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "answer_note_question",
                    "description": "Answer a question about a specific note. Use this when user asks 'Want to know more' or asks questions about a displayed note.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "note_id": {
                                "type": "integer",
                                "description": "The ID of the note to answer questions about"
                            },
                            "question": {
                                "type": "string",
                                "description": "The question the user wants answered about the note"
                            }
                        },
                        "required": ["note_id", "question"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "save_note",
                    "description": "Save a new key note. Use this when user wants to save something important.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "content": {
                                "type": "string",
                                "description": "The content of the note to save"
                            },
                            "day": {
                                "type": "string",
                                "description": "Day of week (optional)"
                            },
                            "date": {
                                "type": "integer",
                                "description": "Day of month (optional, 1-31)"
                            },
                            "month": {
                                "type": "string",
                                "description": "Month name (optional)"
                            },
                            "year": {
                                "type": "integer",
                                "description": "Year (optional)"
                            }
                        },
                        "required": ["content"]
                    }
                }
            }
        ]
    
    def process_query(
        self,
        db: Session,
        user_query: str,
        context: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Process user query using agent with function calling.
        Returns response with actions and results.
        """
        messages = [
            {
                "role": "system",
                "content": """You are a Personal Key Notes Memory Assistant. Your role is to:
1. Help users save important notes
2. Retrieve relevant notes using semantic search when users mention something
3. Answer questions about specific notes when asked
4. Be conversational, helpful, and accurate

Always use the available functions to perform actions. Be natural and helpful in your responses."""
            },
            {
                "role": "user",
                "content": user_query
            }
        ]
        
        if context:
            messages.insert(1, {
                "role": "system",
                "content": f"Context: {context}"
            })
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=self.functions if settings.ENABLE_FUNCTION_CALLING else None,
                tool_choice="auto" if settings.ENABLE_FUNCTION_CALLING else None,
                temperature=0.7
            )
            
            message = response.choices[0].message
            
            # Handle function calls
            if message.tool_calls:
                results = []
                for tool_call in message.tool_calls:
                    function_name = tool_call.function.name
                    import json
                    if isinstance(tool_call.function.arguments, str):
                        function_args = json.loads(tool_call.function.arguments)
                    else:
                        function_args = tool_call.function.arguments
                    
                    if function_name == "search_notes":
                        result = self._search_notes(db, **function_args)
                        results.append({
                            "function": function_name,
                            "result": result
                        })
                    elif function_name == "answer_note_question":
                        result = self._answer_note_question(db, **function_args)
                        results.append({
                            "function": function_name,
                            "result": result
                        })
                    elif function_name == "save_note":
                        result = self._save_note(db, **function_args)
                        results.append({
                            "function": function_name,
                            "result": result
                        })
                
                # Get final response with function results
                messages.append(message)
                for result in results:
                    messages.append({
                        "role": "tool",
                        "tool_call_id": message.tool_calls[0].id,
                        "content": str(result["result"])
                    })
                
                final_response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=0.7
                )
                
                return {
                    "response": final_response.choices[0].message.content,
                    "actions": results,
                    "notes": self._extract_notes_from_results(results)
                }
            else:
                return {
                    "response": message.content,
                    "actions": [],
                    "notes": []
                }
        except Exception as e:
            return {
                "response": f"I encountered an error: {str(e)}",
                "error": str(e),
                "actions": [],
                "notes": []
            }
    
    def _search_notes(
        self,
        db: Session,
        query: str,
        day: str = None,
        date: int = None,
        month: str = None,
        year: int = None
    ) -> Dict[str, Any]:
        """Search notes using semantic search."""
        notes = self.rag_service.semantic_search(
            db, query, day, date, month, year, limit=5
        )
        return {
            "found": len(notes),
            "notes": notes
        }
    
    def _answer_note_question(
        self,
        db: Session,
        note_id: int,
        question: str
    ) -> Dict[str, Any]:
        """Answer question about a specific note."""
        return self.rag_service.answer_question_about_note(db, note_id, question)
    
    def _save_note(
        self,
        db: Session,
        content: str,
        day: str = None,
        date: int = None,
        month: str = None,
        year: int = None
    ) -> Dict[str, Any]:
        """Save a new note with embedding."""
        # Auto-fill date if not provided
        now = datetime.now()
        if not day:
            day = now.strftime("%A")
        if not date:
            date = now.day
        if not month:
            month = now.strftime("%B")
        if not year:
            year = now.year
        
        # Create note
        note = Note(
            content=content,
            day=day,
            date=date,
            month=month,
            year=year
        )
        
        # Generate embedding
        embedding = self.embedding_service.generate_embedding(content)
        note.embedding = embedding
        
        # Save to database
        db.add(note)
        db.commit()
        db.refresh(note)
        
        return {
            "saved": True,
            "note_id": note.id,
            "message": "Note saved successfully"
        }
    
    def _extract_notes_from_results(self, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Extract notes from function results."""
        notes = []
        for result in results:
            if result["function"] == "search_notes" and "notes" in result["result"]:
                notes.extend(result["result"]["notes"])
        return notes

