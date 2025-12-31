"""
API router for voice interaction (STT/TTS).
"""
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.voice_service import VoiceService
from app.agents.memory_agent import MemoryAgent
from app.agents.todo_agent import TodoAgent
from typing import Optional

router = APIRouter(prefix="/api/voice", tags=["voice"])
voice_service = VoiceService()
memory_agent = MemoryAgent()
todo_agent = TodoAgent()


@router.post("/stt")
async def speech_to_text(
    audio: UploadFile = File(...),
    use_whisper: bool = True
):
    """Convert speech to text."""
    try:
        text = voice_service.speech_to_text(audio.file, use_whisper=use_whisper)
        return {"text": text}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/tts")
async def text_to_speech(
    text: str,
    use_openai: bool = True
):
    """Convert text to speech."""
    try:
        audio_data = voice_service.text_to_speech(text, use_openai=use_openai)
        return Response(
            content=audio_data,
            media_type="audio/mpeg" if use_openai else "audio/mp3"
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/query")
async def voice_query(
    audio: UploadFile = File(...),
    module: str = "memory",  # "memory" or "todo"
    use_whisper: bool = True,
    db: Session = Depends(get_db)
):
    """
    Complete voice interaction: STT -> Process -> TTS.
    Module: "memory" for notes, "todo" for tasks.
    """
    try:
        # Step 1: Speech to Text
        user_query = voice_service.speech_to_text(audio.file, use_whisper=use_whisper)
        
        # Step 2: Process query with appropriate agent
        if module == "memory":
            result = memory_agent.process_query(db, user_query)
        elif module == "todo":
            result = todo_agent.process_query(db, user_query)
        else:
            raise HTTPException(status_code=400, detail="Invalid module. Use 'memory' or 'todo'")
        
        # Step 3: Text to Speech
        response_text = result.get("response", "I'm sorry, I couldn't process that request.")
        audio_data = voice_service.text_to_speech(response_text, use_openai=True)
        
        # Return JSON with base64 encoded audio or separate endpoint for audio
        import base64
        audio_base64 = base64.b64encode(audio_data).decode('utf-8')
        
        return {
            "query": user_query,
            "response": response_text,
            "audio_base64": audio_base64,
            "audio_format": "audio/mpeg",
            "actions": result.get("actions", []),
            "data": result.get("notes") or result.get("tasks", [])
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

