"""
Relevance gating service to determine if queries are relevant to retrieved notes.
"""
from openai import OpenAI
from app.config import settings
from typing import Dict, Any


class RelevanceGate:
    """Service for determining relevance of questions to retrieved notes."""
    
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL
    
    def check_relevance(self, note_content: str, question: str) -> Dict[str, Any]:
        """
        Check if a question is relevant to a note.
        Returns dict with 'relevant' (bool) and 'reasoning' (str).
        """
        prompt = f"""You are a relevance checker. Determine if the following question is directly related to the provided note.

Note content: "{note_content}"

Question: "{question}"

Respond with JSON only:
{{
    "relevant": true/false,
    "reasoning": "brief explanation"
}}

If the question asks about information that can be answered using the note content, it's relevant.
If the question is about something completely different, it's not relevant."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a JSON-only response assistant. Always respond with valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.1
            )
            
            import json
            result = json.loads(response.choices[0].message.content)
            return {
                "relevant": result.get("relevant", False),
                "reasoning": result.get("reasoning", "")
            }
        except Exception as e:
            # Default to relevant if check fails to avoid blocking legitimate queries
            return {
                "relevant": True,
                "reasoning": f"Relevance check failed: {str(e)}"
            }


