# cortex/llm/factory.py

"""
Factory Pattern + DIP:
Creates concrete providers based on config, returns interfaces.
The rest of the application never imports concrete provider classes.
"""

import os
from dataclasses import dataclass
from cortex.interfaces.llm import TextGenerator, TextEmbedder

@dataclass
class LLMConfig:
    provider: str
    model: str
    api_key_env: str = ""
    base_url: str = "http://localhost:11434"
    embedding_provider: str = ""
    embedding_model: str = ""

class ProviderFactory:

    @staticmethod
    def create_generator(config: LLMConfig) -> TextGenerator:
        """Returns TextGenerator interface — caller never knows the concrete type"""
        api_key = os.environ.get(config.api_key_env, None)

        if config.provider == "openai":
            from cortex.llm.openai_provider import OpenAIProvider
            return OpenAIProvider(model=config.model, api_key=api_key)
        elif config.provider == "gemini":
            from cortex.llm.gemini_provider import GeminiProvider
            return GeminiProvider(model=config.model, api_key=api_key)
        elif config.provider == "groq":
            from cortex.llm.groq_provider import GroqProvider
            return GroqProvider(model=config.model, api_key=api_key)
        elif config.provider == "ollama":
            from cortex.llm.ollama_provider import OllamaProvider
            return OllamaProvider(model=config.model, base_url=config.base_url)
        raise ValueError(f"Unknown provider: {config.provider}")

    @staticmethod
    def create_embedder(config: LLMConfig) -> TextEmbedder:
        """
        Returns TextEmbedder interface.
        For Groq (no embedding support), falls back to Ollama embeddings.
        """
        api_key = os.environ.get(config.api_key_env, None)

        if config.provider == "openai":
            from cortex.llm.openai_provider import OpenAIProvider
            return OpenAIProvider(model=config.model, api_key=api_key)
        elif config.provider == "gemini":
            from cortex.llm.gemini_provider import GeminiProvider
            return GeminiProvider(model=config.model, api_key=api_key)
        elif config.provider == "ollama":
            from cortex.llm.ollama_provider import OllamaProvider
            return OllamaProvider(
                embedding_model=config.embedding_model or "nomic-embed-text",
                base_url=config.base_url
            )
        elif config.provider == "groq":
            # ISP benefit: Groq can't embed, so we use a different embedder
            from cortex.llm.ollama_provider import OllamaProvider
            return OllamaProvider(embedding_model="nomic-embed-text")
        raise ValueError(f"No embedder for: {config.provider}")