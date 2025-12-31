from pydantic_settings import BaseSettings
from typing import Optional, List


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Database
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/memory_assistant"
    
    # OpenAI
    OPENAI_API_KEY: str
    OPENAI_MODEL: str = "gpt-4o-mini"
    OPENAI_EMBEDDING_MODEL: str = "text-embedding-3-small"
    
    # Voice Services
    GOOGLE_STT_ENABLED: bool = True
    GOOGLE_TTS_ENABLED: bool = True
    WHISPER_ENABLED: bool = True
    GOOGLE_APPLICATION_CREDENTIALS: Optional[str] = None
    
    # RAG Settings
    SIMILARITY_THRESHOLD: float = 0.7
    MAX_RETRIEVAL_RESULTS: int = 5
    
    # Agent Settings
    ENABLE_FUNCTION_CALLING: bool = True
    
    #  CORS (string, NOT list)
    CORS_ORIGINS: str = "*"

    @property
    def cors_origins_list(self) -> List[str]:
        if self.CORS_ORIGINS == "*":
            return ["*"]
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
