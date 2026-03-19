# cortex/interfaces/llm.py

"""
ISP: Separate interfaces for generation and embedding.
Why: Groq can generate but can't embed. Forcing it to implement
embed() would violate ISP and require NotImplementedError hacks.
By splitting, each provider implements only what it can do,
and each consumer depends only on what it needs.
"""

from abc import ABC, abstractmethod
from typing import List

class TextGenerator(ABC):
    """Interface for LLM text generation"""

    @abstractmethod
    def generate(self, prompt: str, system_prompt: str = None) -> str:
        """Generate a text response"""
        pass

    @abstractmethod
    def generate_structured(self, prompt: str, format_hint: str = "json") -> str:
        """Generate structured output (JSON). Used by agent planner."""
        pass


class TextEmbedder(ABC):
    """Interface for text embedding generation"""

    @abstractmethod
    def embed(self, text: str) -> List[float]:
        """Generate embedding vector for a single text"""
        pass

    @abstractmethod
    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """Batch embed multiple texts for efficiency"""
        pass


class FullLLMProvider(TextGenerator, TextEmbedder):
    """
    Combined interface for providers that support both.
    OpenAI, Gemini, and Ollama implement this.
    Groq only implements TextGenerator.
    
    LSP: Any FullLLMProvider can replace another without
    breaking the system, because they share the same contract.
    """
    pass# cortex/interfaces/llm.py

"""
ISP: Separate interfaces for generation and embedding.
Why: Groq can generate but can't embed. Forcing it to implement
embed() would violate ISP and require NotImplementedError hacks.
By splitting, each provider implements only what it can do,
and each consumer depends only on what it needs.
"""

from abc import ABC, abstractmethod
from typing import List

class TextGenerator(ABC):
    """Interface for LLM text generation"""

    @abstractmethod
    def generate(self, prompt: str, system_prompt: str = None) -> str:
        """Generate a text response"""
        pass

    @abstractmethod
    def generate_structured(self, prompt: str, format_hint: str = "json") -> str:
        """Generate structured output (JSON). Used by agent planner."""
        pass


class TextEmbedder(ABC):
    """Interface for text embedding generation"""

    @abstractmethod
    def embed(self, text: str) -> List[float]:
        """Generate embedding vector for a single text"""
        pass

    @abstractmethod
    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """Batch embed multiple texts for efficiency"""
        pass


class FullLLMProvider(TextGenerator, TextEmbedder):
    """
    Combined interface for providers that support both.
    OpenAI, Gemini, and Ollama implement this.
    Groq only implements TextGenerator.
    
    LSP: Any FullLLMProvider can replace another without
    breaking the system, because they share the same contract.
    """
    pass