"""
Main FastAPI application entry point.
"""
from dotenv import load_dotenv
load_dotenv()   # MUST be at the top

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import init_db
from app.routers import notes, todos, voice, auth

# Initialize FastAPI app
app = FastAPI(
    title="Personal AI Memory Assistant",
    description="A personal AI assistant with memory and to-do management",
    version="1.0.0"
)

# FIXED CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,  # 👈 IMPORTANT FIX
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(notes.router)
app.include_router(todos.router)
app.include_router(voice.router)


@app.on_event("startup")
async def startup_event():
    """Initialize database on startup."""
    init_db()


@app.get("/")
async def root():
    return {
        "message": "Personal AI Memory Assistant API",
        "version": "1.0.0",
        "modules": ["notes", "todos", "voice"]
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}
