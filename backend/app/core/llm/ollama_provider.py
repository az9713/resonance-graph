"""
Ollama (local) LLM provider implementation.
"""
import httpx
from typing import List
from .base import BaseLLMProvider
from app.config import Settings


class OllamaProvider(BaseLLMProvider):
    """LLM provider using locally-running Ollama."""

    def __init__(self, settings: Settings):
        self.base_url = settings.ollama_base_url
        self.model = settings.ollama_model

    async def summarize(self, content: str, max_tokens: int = 500) -> str:
        """Generate a summary using Ollama."""
        prompt = (
            "Summarize the following content in 2-3 sentences, "
            "focusing on the key intellectual concepts and ideas. "
            "Be concise but capture the essential meaning.\n\n"
            f"{content[:8000]}"
        )

        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {"num_predict": max_tokens}
                },
                timeout=60.0
            )
            response.raise_for_status()
            return response.json()["response"].strip()

    async def extract_tags(self, content: str, max_tags: int = 5) -> List[str]:
        """Extract topic tags using Ollama."""
        prompt = (
            f"Extract exactly {max_tags} topic tags from this content. "
            "Return ONLY comma-separated tags, no explanations.\n\n"
            f"{content[:4000]}"
        )

        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {"num_predict": 100}
                },
                timeout=30.0
            )
            response.raise_for_status()
            tags_text = response.json()["response"].strip()
            tags = [tag.strip() for tag in tags_text.split(",")]
            return tags[:max_tags]

    @property
    def provider_name(self) -> str:
        return "ollama"
