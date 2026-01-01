"""
Ollama (local) embedding provider implementation.
"""
import httpx
from typing import List
from .base import BaseEmbeddingProvider
from app.config import Settings


class OllamaEmbeddingProvider(BaseEmbeddingProvider):
    """Embedding provider using locally-running Ollama."""

    # Common embedding model dimensions
    DIMENSIONS = {
        "nomic-embed-text": 768,
        "mxbai-embed-large": 1024,
        "all-minilm": 384,
    }

    def __init__(self, settings: Settings):
        self.base_url = settings.ollama_base_url
        self.model = settings.ollama_embedding_model
        self._dimension = self.DIMENSIONS.get(self.model, 768)

    async def embed(self, text: str) -> List[float]:
        """Generate embedding using Ollama."""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/api/embeddings",
                json={
                    "model": self.model,
                    "prompt": text[:8000]
                },
                timeout=30.0
            )
            response.raise_for_status()
            return response.json()["embedding"]

    async def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts."""
        # Ollama doesn't support batch embedding, process one at a time
        embeddings = []
        async with httpx.AsyncClient() as client:
            for text in texts:
                response = await client.post(
                    f"{self.base_url}/api/embeddings",
                    json={
                        "model": self.model,
                        "prompt": text[:8000]
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                embeddings.append(response.json()["embedding"])
        return embeddings

    @property
    def dimension(self) -> int:
        return self._dimension

    @property
    def provider_name(self) -> str:
        return "ollama"
