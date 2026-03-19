# cortex/llm/groq_provider.py

from groq import Groq
from cortex.interfaces.llm import TextGenerator  # ISP: only TextGenerator
from typing import List

class GroqProvider(TextGenerator):
    """
    ISP IN ACTION:
    Groq only implements TextGenerator because it has no embedding API.
    It is NOT forced to implement embed() with NotImplementedError.
    Components that need embeddings receive a TextEmbedder separately.
    """

    def __init__(self, model: str = "llama-3.3-70b-versatile", api_key: str = None):
        self.client = Groq(api_key=api_key)
        self.model = model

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
            {"role": "system", "content": f"Respond ONLY with valid {format_hint}."},
            {"role": "user", "content": prompt}
        ]
        response = self.client.chat.completions.create(
            model=self.model, messages=messages, temperature=0.1,
            response_format={"type": "json_object"}
        )
        return response.choices[0].message.content