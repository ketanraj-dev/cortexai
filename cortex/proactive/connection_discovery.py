# cortex/proactive/connection_discovery.py

import json
import random
from typing import List
from cortex.interfaces.llm import TextGenerator, TextEmbedder
from cortex.interfaces.storage import VectorIndex, DocumentStore, ConnectionStore

class ConnectionDiscovery:
    """SRP: Only discovers connections between document pairs."""

    def __init__(self, generator: TextGenerator, embedder: TextEmbedder,
                 vector_index: VectorIndex, document_store: DocumentStore,
                 connection_store: ConnectionStore):
        self.generator = generator
        self.embedder = embedder
        self.vector_index = vector_index
        self.document_store = document_store
        self.connection_store = connection_store

    def run_session(self, n_pairs: int = 10) -> List[dict]:
        pairs = self._smart_sample(n_pairs)
        connections = []
        for doc_a, doc_b in pairs:
            result = self._analyze_pair(doc_a, doc_b)
            if result and result.get('score', 0) >= 7:
                self.connection_store.save_connection(
                    doc_a=doc_a['source_path'], doc_b=doc_b['source_path'],
                    connection_text=result['connection'],
                    insight=result['insight'], score=result['score']
                )
                connections.append(result)
        return connections

    def _smart_sample(self, n: int) -> list:
        all_docs = self.document_store.get_all_documents()
        if len(all_docs) < 2:
            return []

        recent = self.document_store.get_recent_documents(days=14)
        pairs = []

        # 40% recent pairs
        for _ in range(int(n * 0.4)):
            if recent and len(all_docs) >= 2:
                a, b = random.choice(recent), random.choice(all_docs)
                if a['source_path'] != b['source_path']:
                    pairs.append((a, b))

        # 30% cross-topic pairs
        topic_groups = {}
        for doc in all_docs:
            tags = json.loads(doc.get('tags', '[]'))
            key = tags[0] if tags else 'untagged'
            topic_groups.setdefault(key, []).append(doc)
        topics = list(topic_groups.keys())
        for _ in range(int(n * 0.3)):
            if len(topics) >= 2:
                t1, t2 = random.sample(topics, 2)
                pairs.append((random.choice(topic_groups[t1]), random.choice(topic_groups[t2])))

        # 30% random
        for _ in range(n - len(pairs)):
            if len(all_docs) >= 2:
                pairs.append(tuple(random.sample(all_docs, 2)))

        return pairs

    def _analyze_pair(self, doc_a: dict, doc_b: dict) -> dict:
        chunks_a = self.vector_index.search(self.embedder.embed(doc_a['title']), n_results=3,
                    filter_metadata={"source": doc_a['source_path']})
        chunks_b = self.vector_index.search(self.embedder.embed(doc_b['title']), n_results=3,
                    filter_metadata={"source": doc_b['source_path']})

        content_a = "\n".join(chunks_a.get('documents', [[]])[0] or [])[:800]
        content_b = "\n".join(chunks_b.get('documents', [[]])[0] or [])[:800]

        prompt = f"""Find non-obvious connections between these documents.

Doc A "{doc_a['title']}": {content_a}
Doc B "{doc_b['title']}": {content_b}

JSON response:
{{"connection": "1-2 sentences", "insight": "why useful", "score": 0-10}}
"Both about technology" = score 0. Only non-obvious connections score high."""

        try:
            result = json.loads(self.generator.generate_structured(prompt))
            result.update({'doc_a_title': doc_a['title'], 'doc_b_title': doc_b['title'],
                          'doc_a_path': doc_a['source_path'], 'doc_b_path': doc_b['source_path']})
            return result
        except (json.JSONDecodeError, ValueError):
            return None