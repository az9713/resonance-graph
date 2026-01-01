"""
OpenAI embedding provider implementation.
"""
from openai import AsyncOpenAI
from typing import List
from .base import BaseEmbeddingProvider
from app.config import Settings


class OpenAIEmbeddingProvider(BaseEmbeddingProvider):
    """Embedding provider using OpenAI's embedding API."""

    # Embedding dimensions by model
    DIMENSIONS = {
        "text-embedding-3-small": 1536,
        "text-embedding-3-large": 3072,
        "text-embedding-ada-002": 1536,
    }

    def __init__(self, settings: Settings):
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)
        self.model = settings.openai_embedding_model
        self._dimension = self.DIMENSIONS.get(self.model, 1536)

    async def embed(self, text: str) -> List[float]:
        """Generate embedding using OpenAI."""
        response = await self.client.embeddings.create(
            model=self.model,
            input=text[:8000]  # OpenAI has input limits
        )
        return response.data[0].embedding

    async def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts."""
        # Truncate each text
        truncated = [t[:8000] for t in texts]

        response = await self.client.embeddings.create(
            model=self.model,
            input=truncated
        )

        # Sort by index to maintain order
        sorted_data = sorted(response.data, key=lambda x: x.index)
        return [d.embedding for d in sorted_data]

    @property
    def dimension(self) -> int:
        return self._dimension

    @property
    def provider_name(self) -> str:
        return "openai"
