"""
FastAPI dependencies for dependency injection.
"""
from functools import lru_cache
from app.config import Settings, get_settings
from app.core.llm import LLMProviderFactory, BaseLLMProvider
from app.core.embeddings import EmbeddingProviderFactory, BaseEmbeddingProvider
from app.core.vectordb import ChromaDBClient


@lru_cache()
def get_chroma_client() -> ChromaDBClient:
    """Get cached ChromaDB client instance."""
    settings = get_settings()
    return ChromaDBClient(
        persist_directory=settings.chroma_persist_directory,
        collection_name=settings.chroma_collection_name
    )


@lru_cache()
def get_llm_provider() -> BaseLLMProvider:
    """Get cached LLM provider instance."""
    settings = get_settings()
    return LLMProviderFactory.create(settings)


@lru_cache()
def get_embedding_provider() -> BaseEmbeddingProvider:
    """Get cached embedding provider instance."""
    settings = get_settings()
    return EmbeddingProviderFactory.create(settings)
