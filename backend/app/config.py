"""
Configuration management using Pydantic Settings.
Reads from environment variables and .env files.
"""
from pydantic_settings import BaseSettings
from typing import Literal, Optional
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings with support for multiple LLM providers."""

    # Application
    app_name: str = "Resonance Graph API"
    debug: bool = False

    # Provider Selection
    llm_provider: Literal["openai", "anthropic", "gemini", "ollama"] = "openai"
    embedding_provider: Literal["openai", "gemini", "ollama"] = "openai"

    # OpenAI Configuration
    openai_api_key: Optional[str] = None
    openai_model: str = "gpt-4o-mini"
    openai_embedding_model: str = "text-embedding-3-small"

    # Anthropic Configuration
    anthropic_api_key: Optional[str] = None
    anthropic_model: str = "claude-3-haiku-20240307"

    # Google Gemini Configuration
    gemini_api_key: Optional[str] = None
    gemini_model: str = "gemini-1.5-flash"
    gemini_embedding_model: str = "text-embedding-004"

    # Ollama Configuration (Local)
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2"
    ollama_embedding_model: str = "nomic-embed-text"

    # ChromaDB Configuration
    chroma_persist_directory: str = "./chroma_data"
    chroma_collection_name: str = "resonance_events"

    # Matching Configuration
    similarity_threshold: float = 0.75
    time_window_hours: int = 24
    max_matches: int = 5

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance.
    Using lru_cache ensures we only read env once.
    """
    return Settings()
