# cortex/retrieval/keyword_search.py

from rank_bm25 import BM25Okapi
from typing import List
import re

class BM25KeywordSearch:
    """SRP: Only does BM25 keyword search"""

    def __init__(self):
        self.corpus = []
        self.chunk_ids = []
        self.chunk_texts = []
        self.bm25 = None

    def build_index(self, chunk_data: List[dict]) -> None:
        self.corpus = [self._tokenize(c['text']) for c in chunk_data]
        self.chunk_ids = [c['id'] for c in chunk_data]
        self.chunk_texts = [c['text'] for c in chunk_data]
        if self.corpus:
            self.bm25 = BM25Okapi(self.corpus)

    def search(self, query: str, n_results: int = 20) -> List[dict]:
        if not self.bm25:
            return []
        scores = self.bm25.get_scores(self._tokenize(query))
        top_indices = scores.argsort()[-n_results:][::-1]
        return [
            {"chunk_id": self.chunk_ids[i], "text": self.chunk_texts[i],
             "score": float(scores[i])}
            for i in top_indices if scores[i] > 0
        ]

    def _tokenize(self, text: str) -> List[str]:
        text = re.sub(r'[^\w\s]', ' ', text.lower())
        return [w for w in text.split() if len(w) > 2]