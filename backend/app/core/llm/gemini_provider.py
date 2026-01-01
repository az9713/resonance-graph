"""
Google Gemini LLM provider implementation.
"""
import google.generativeai as genai
from typing import List
from .base import BaseLLMProvider
from app.config import Settings


class GeminiProvider(BaseLLMProvider):
    """LLM provider using Google's Gemini API."""

    def __init__(self, settings: Settings):
        genai.configure(api_key=settings.gemini_api_key)
        self.model = genai.GenerativeModel(settings.gemini_model)

    async def summarize(self, content: str, max_tokens: int = 500) -> str:
        """Generate a summary using Gemini."""
        prompt = (
            "Summarize the following content in 2-3 sentences, "
            "focusing on the key intellectual concepts and ideas. "
            "Be concise but capture the essential meaning.\n\n"
            f"{content[:8000]}"
        )

        # Gemini's generate_content is synchronous, but we can run it
        response = await self._generate_async(prompt)
        return response.strip()

    async def extract_tags(self, content: str, max_tags: int = 5) -> List[str]:
        """Extract topic tags using Gemini."""
        prompt = (
            f"Extract exactly {max_tags} topic tags from this content. "
            "Return ONLY comma-separated tags, no explanations.\n\n"
            f"{content[:4000]}"
        )

        response = await self._generate_async(prompt)
        tags = [tag.strip() for tag in response.split(",")]
        return tags[:max_tags]

    async def _generate_async(self, prompt: str) -> str:
        """
        Wrapper to run Gemini's synchronous API.
        In production, consider using asyncio.to_thread for CPU-bound ops.
        """
        import asyncio
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None,
            lambda: self.model.generate_content(prompt)
        )
        return response.text

    @property
    def provider_name(self) -> str:
        return "gemini"
