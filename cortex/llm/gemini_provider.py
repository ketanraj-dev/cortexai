# cortex/llm/gemini_provider.py

import google.generativeai as genai
from cortex.interfaces.llm import FullLLMProvider
from typing import List

class GeminiProvider(FullLLMProvider):
    """Gemini implementation — supports both generation and embedding"""

    def __init__(self, model: str = "gemini-2.0-flash", api_key: str = None):
        if api_key:
            genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model)

    def generate(self, prompt: str, system_prompt: str = None) -> str:
        full_prompt = f"{system_prompt}\n\n{prompt}" if system_prompt else prompt
        response = self.model.generate_content(full_prompt)
        return response.text

    def generate_structured(self, prompt: str, format_hint: str = "json") -> str:
        full_prompt = f"Respond ONLY with valid {format_hint}. No explanation.\n\n{prompt}"
        response = self.model.generate_content(full_prompt)
        return response.text

    def embed(self, text: str) -> List[float]:
        result = genai.embed_content(model="models/text-embedding-004", content=text)
        return result['embedding']

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        return [self.embed(text) for text in texts]