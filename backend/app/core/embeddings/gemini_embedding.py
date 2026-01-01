"""
Google Gemini embedding provider implementation.
"""
import google.generativeai as genai
import asyncio
from typing import List
from .base import BaseEmbeddingProvider
from app.config import Settings


class GeminiEmbeddingProvider(BaseEmbeddingProvider):
    """Embedding provider using Google's Gemini embedding API."""

    def __init__(self, settings: Settings):
        genai.configure(api_key=settings.gemini_api_key)
        self.model = settings.gemini_embedding_model
        self._dimension = 768  # Gemini text-embedding-004 dimension

    async def embed(self, text: str) -> List[float]:
        """Generate embedding using Gemini."""
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            None,
            lambda: genai.embed_content(
                model=f"models/{self.model}",
                content=text[:8000]
            )
        )
        return result["embedding"]

    async def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts."""
        # Gemini doesn't have native batch embedding, so we process sequentially
        # Could be optimized with asyncio.gather if needed
        embeddings = []
        for text in texts:
            embedding = await self.embed(text[:8000])
            embeddings.append(embedding)
        return embeddings

    @property
    def dimension(self) -> int:
        return self._dimension

    @property
    def provider_name(self) -> str:
        return "gemini"
