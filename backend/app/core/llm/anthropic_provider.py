"""
Anthropic Claude LLM provider implementation.
"""
import anthropic
from typing import List
from .base import BaseLLMProvider
from app.config import Settings


class AnthropicProvider(BaseLLMProvider):
    """LLM provider using Anthropic's Claude API."""

    def __init__(self, settings: Settings):
        self.client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)
        self.model = settings.anthropic_model

    async def summarize(self, content: str, max_tokens: int = 500) -> str:
        """Generate a summary using Claude."""
        response = await self.client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            messages=[
                {
                    "role": "user",
                    "content": (
                        "Summarize the following content in 2-3 sentences, "
                        "focusing on the key intellectual concepts and ideas. "
                        "Be concise but capture the essential meaning.\n\n"
                        f"{content[:8000]}"
                    )
                }
            ]
        )
        return response.content[0].text.strip()

    async def extract_tags(self, content: str, max_tags: int = 5) -> List[str]:
        """Extract topic tags using Claude."""
        response = await self.client.messages.create(
            model=self.model,
            max_tokens=100,
            messages=[
                {
                    "role": "user",
                    "content": (
                        f"Extract exactly {max_tags} topic tags from this content. "
                        "Return ONLY comma-separated tags, no explanations.\n\n"
                        f"{content[:4000]}"
                    )
                }
            ]
        )
        tags_text = response.content[0].text.strip()
        tags = [tag.strip() for tag in tags_text.split(",")]
        return tags[:max_tags]

    @property
    def provider_name(self) -> str:
        return "anthropic"
