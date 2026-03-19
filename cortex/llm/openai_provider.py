# cortex/llm/openai_provider.py

from openai import OpenAI
from cortex.interfaces.llm import FullLLMProvider
from typing import List

class OpenAIProvider(FullLLMProvider):
    """OpenAI implementation — supports both generation and embedding"""

    def __init__(self, model: str = "gpt-4o-mini",
                 embedding_model: str = "text-embedding-3-small",
                 api_key: str = None):
        self.client = OpenAI(api_key=api_key)
        self.model = model
        self.embedding_model = embedding_model

    def generate(self, prompt: str, system_prompt: str = None) -> str:
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        response = self.client.chat.completions.create(
            model=self.model, messages=messages, temperature=0.3
        )
        return response.choices[0].message.content

    def generate_structured(self, prompt: str, format_hint: str = "json") -> str:
        messages = [
            {"role": "system", "content": f"Respond ONLY with valid {format_hint}. No explanation."},
            {"role": "user", "content": prompt}
        ]
        response = self.client.chat.completions.create(
            model=self.model, messages=messages, temperature=0.1,
            response_format={"type": "json_object"}
        )
        return response.choices[0].message.content

    def embed(self, text: str) -> List[float]:
        response = self.client.embeddings.create(
            model=self.embedding_model, input=text
        )
        return response.data[0].embedding

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        response = self.client.embeddings.create(
            model=self.embedding_model, input=texts
        )
        return [item.embedding for item in response.data]