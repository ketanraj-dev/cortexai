# tests/mocks/mock_generator.py

"""
Because everything depends on interfaces, testing is trivial.
We mock the interface, not the concrete class.
No API keys needed. No database needed. No Ollama needed.
"""

from cortex.interfaces.llm import TextGenerator, TextEmbedder
from typing import List

class MockGenerator(TextGenerator):
    """Returns predictable responses for testing"""

    def __init__(self, responses: dict = None):
        self.responses = responses or {}
        self.call_log = []

    def generate(self, prompt: str, system_prompt: str = None) -> str:
        self.call_log.append({"prompt": prompt, "system": system_prompt})
        for keyword, response in self.responses.items():
            if keyword.lower() in prompt.lower():
                return response
        return "Mock response"

    def generate_structured(self, prompt: str, format_hint: str = "json") -> str:
        self.call_log.append({"prompt": prompt, "format": format_hint})
        for keyword, response in self.responses.items():
            if keyword.lower() in prompt.lower():
                return response
        return '{"result": "mock"}'


class MockEmbedder(TextEmbedder):
    """Returns deterministic embeddings for testing"""

    def embed(self, text: str) -> List[float]:
        # Simple hash-based embedding for reproducible tests
        hash_val = hash(text) % 1000
        return [hash_val / 1000.0] * 384

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        return [self.embed(t) for t in texts]