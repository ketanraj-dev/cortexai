    # cortex/retrieval/reranker.py

from typing import List
from cortex.interfaces.llm import TextGenerator  # ISP: only needs generation

class LLMReranker:
    """
    ISP IN ACTION: Depends on TextGenerator, not FullLLMProvider.
    It never needs embeddings. If we passed FullLLMProvider,
    that would be a needless dependency.
    """

    def __init__(self, generator: TextGenerator):
        self.generator = generator

    def rerank(self, query: str, chunks: List[dict], top_k: int = 5) -> List[dict]:
        scored = []
        for chunk in chunks:
            score = self._score_relevance(query, chunk['text'])
            scored.append({**chunk, 'relevance_score': score})
        scored.sort(key=lambda x: x['relevance_score'], reverse=True)
        return scored[:top_k]

    def _score_relevance(self, query: str, text: str) -> int:
        prompt = f"""Rate relevance of this passage to the question (0-10).
Question: {query}
Passage: {text[:500]}
Respond with ONLY a number."""
        try:
            return int(self.generator.generate(prompt).strip().split()[0])
        except (ValueError, IndexError):
            return 5