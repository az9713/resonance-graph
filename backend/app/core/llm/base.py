"""
Abstract base class for LLM providers.
All LLM providers must implement this interface.
"""
from abc import ABC, abstractmethod
from typing import List


class BaseLLMProvider(ABC):
    """
    Abstract base class for LLM providers.

    This follows the Strategy pattern, allowing us to swap providers
    without changing the consuming code.
    """

    @abstractmethod
    async def summarize(self, content: str, max_tokens: int = 500) -> str:
        """
        Generate a concise summary of the content.

        Args:
            content: The raw text to summarize
            max_tokens: Maximum tokens in the response

        Returns:
            A 2-3 sentence summary focusing on key concepts
        """
        pass

    @abstractmethod
    async def extract_tags(self, content: str, max_tags: int = 5) -> List[str]:
        """
        Extract topic tags from the content.

        Args:
            content: The raw text to analyze
            max_tags: Maximum number of tags to extract

        Returns:
            List of topic tags (e.g., ["AI", "Machine Learning", "NLP"])
        """
        pass

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Return the name of this provider."""
        pass
