# cortex/llm/ollama_provider.py

import requests
from cortex.interfaces.llm import FullLLMProvider
from typing import List

class OllamaProvider(FullLLMProvider):
    """Ollama implementation — fully local, supports both generation and embedding"""

    def __init__(self, model: str = "llama3.2:3b",
                 embedding_model: str = "nomic-embed-text",
                 base_url: str = "http://localhost:11434"):
        self.model = model
        self.embedding_model = embedding_model
        self.base_url = base_url

    def generate(self, prompt: str, system_prompt: str = None) -> str:
        payload = {"model": self.model, "prompt": prompt, "stream": False}
        if system_prompt:
            payload["system"] = system_prompt
        response = requests.post(f"{self.base_url}/api/generate", json=payload)
        return response.json()["response"]

    def generate_structured(self, prompt: str, format_hint: str = "json") -> str:
        return self.generate(
            f"Respond ONLY with valid {format_hint}. No extra text.\n\n{prompt}",
            system_prompt="You output only valid JSON. No explanation."
        )

    def embed(self, text: str) -> List[float]:
        response = requests.post(
            f"{self.base_url}/api/embeddings",
            json={"model": self.embedding_model, "prompt": text}
        )
        return response.json()["embedding"]

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        return [self.embed(text) for text in texts]