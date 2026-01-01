"""
Factory for creating embedding provider instances.
"""
from typing import Dict, Type
from app.config import Settings
from .base import BaseEmbeddingProvider
from .openai_embedding import OpenAIEmbeddingProvider
from .gemini_embedding import GeminiEmbeddingProvider
from .ollama_embedding import OllamaEmbeddingProvider


class EmbeddingProviderFactory:
    """
    Factory class for creating embedding providers.

    Usage:
        settings = get_settings()
        embedder = EmbeddingProviderFactory.create(settings)
        vector = await embedder.embed(text)
    """

    _providers: Dict[str, Type[BaseEmbeddingProvider]] = {
        "openai": OpenAIEmbeddingProvider,
        "gemini": GeminiEmbeddingProvider,
        "ollama": OllamaEmbeddingProvider,
    }

    @classmethod
    def create(cls, settings: Settings) -> BaseEmbeddingProvider:
        """
        Create an embedding provider instance based on settings.

        Args:
            settings: Application settings containing provider choice

        Returns:
            An instance of the configured embedding provider

        Raises:
            ValueError: If the configured provider is not supported
        """
        provider_name = settings.embedding_provider.lower()

        if provider_name not in cls._providers:
            available = ", ".join(cls._providers.keys())
            raise ValueError(
                f"Unknown embedding provider: {provider_name}. "
                f"Available providers: {available}"
            )

        provider_class = cls._providers[provider_name]
        return provider_class(settings)

    @classmethod
    def available_providers(cls) -> list:
        """Return list of available provider names."""
        return list(cls._providers.keys())
