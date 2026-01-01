"""
OpenAI LLM provider implementation.
"""
from openai import AsyncOpenAI
from typing import List
from .base import BaseLLMProvider
from app.config import Settings


class OpenAIProvider(BaseLLMProvider):
    """LLM provider using OpenAI's API (GPT models)."""

    def __init__(self, settings: Settings):
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)
        self.model = settings.openai_model

    async def summarize(self, content: str, max_tokens: int = 500) -> str:
        """Generate a summary using OpenAI."""
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a precise summarizer. Summarize the following content "
                        "in 2-3 sentences, focusing on the key intellectual concepts and ideas. "
                        "Be concise but capture the essential meaning."
                    )
                },
                {"role": "user", "content": content[:8000]}  # Limit input size
            ],
            max_tokens=max_tokens,
            temperature=0.3  # Lower temperature for more consistent summaries
        )
        return response.choices[0].message.content.strip()

    async def extract_tags(self, content: str, max_tags: int = 5) -> List[str]:
        """Extract topic tags using OpenAI."""
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        f"Extract exactly {max_tags} topic tags from the content. "
                        "Return ONLY comma-separated tags, no explanations. "
                        "Example: AI, Machine Learning, Neural Networks, Deep Learning, NLP"
                    )
                },
                {"role": "user", "content": content[:4000]}
            ],
            max_tokens=100,
            temperature=0.3
        )
        tags_text = response.choices[0].message.content.strip()
        tags = [tag.strip() for tag in tags_text.split(",")]
        return tags[:max_tags]

    @property
    def provider_name(self) -> str:
        return "openai"
