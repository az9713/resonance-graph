"""
Factory for creating LLM provider instances.
Uses the Factory pattern to instantiate the correct provider based on config.
"""
from typing import Dict, Type
from app.config import Settings
from .base import BaseLLMProvider
from .openai_provider import OpenAIProvider
from .anthropic_provider import AnthropicProvider
from .gemini_provider import GeminiProvider
from .ollama_provider import OllamaProvider


class LLMProviderFactory:
    """
    Factory class for creating LLM providers.

    Usage:
        settings = get_settings()
        llm = LLMProviderFactory.create(settings)
        summary = await llm.summarize(text)
    """

    _providers: Dict[str, Type[BaseLLMProvider]] = {
        "openai": OpenAIProvider,
        "anthropic": AnthropicProvider,
        "gemini": GeminiProvider,
        "ollama": OllamaProvider,
    }

    @classmethod
    def create(cls, settings: Settings) -> BaseLLMProvider:
        """
        Create an LLM provider instance based on settings.

        Args:
            settings: Application settings containing provider choice

        Returns:
            An instance of the configured LLM provider

        Raises:
            ValueError: If the configured provider is not supported
        """
        provider_name = settings.llm_provider.lower()

        if provider_name not in cls._providers:
            available = ", ".join(cls._providers.keys())
            raise ValueError(
                f"Unknown LLM provider: {provider_name}. "
                f"Available providers: {available}"
            )

        provider_class = cls._providers[provider_name]
        return provider_class(settings)

    @classmethod
    def available_providers(cls) -> list:
        """Return list of available provider names."""
        return list(cls._providers.keys())
