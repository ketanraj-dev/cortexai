# cortex/proactive/contradiction_detector.py

import json
from cortex.interfaces.llm import TextGenerator, TextEmbedder
from cortex.interfaces.storage import VectorIndex

class ContradictionDetector:
    """SRP: Only detects contradictions between documents."""

    def __init__(self, generator: TextGenerator, embedder: TextEmbedder,
                 vector_index: VectorIndex):
        self.generator = generator
        self.embedder = embedder
        self.vector_index = vector_index

    def detect(self, new_content: str, new_title: str) -> list:
        embedding = self.embedder.embed(new_content[:1000])
        related = self.vector_index.search(embedding, n_results=5)

        if not related.get('documents') or not related['documents'][0]:
            return []

        related_text = "\n\n".join(
            f"[{meta.get('source', 'unknown')}]: {text[:300]}"
            for text, meta in zip(related['documents'][0], related['metadatas'][0])
            if meta.get('source', '') != new_title
        )

        if not related_text.strip():
            return []

        prompt = f"""Check if this new document contradicts existing knowledge.

New document "{new_title}": {new_content[:1000]}

Existing knowledge:
{related_text}

Respond as JSON:
{{"contradictions": [{{"existing_source": "filename", "detail": "what contradicts"}}]}}
If no contradictions, return {{"contradictions": []}}"""

        try:
            result = json.loads(self.generator.generate_structured(prompt))
            return result.get('contradictions', [])
        except (json.JSONDecodeError, ValueError):
            return []