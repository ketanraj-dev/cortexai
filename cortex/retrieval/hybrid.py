# cortex/retrieval/hybrid.py

from typing import List
from cortex.interfaces.retrieval import Retriever
from cortex.interfaces.storage import VectorIndex

class HybridRetriever(Retriever):
    """
    Combines vector + BM25 using Reciprocal Rank Fusion.
    Implements Retriever interface (DIP).
    """

    def __init__(self, vector_index: VectorIndex,
                 keyword_search: BM25KeywordSearch,
                 rrf_k: int = 60):
        self.vector_index = vector_index
        self.keyword_search = keyword_search
        self.rrf_k = rrf_k

    def search(self, query: str, query_embedding: List[float],
               n_results: int = 10) -> List[dict]:
        vector_results = self.vector_index.search(query_embedding, n_results=20)
        keyword_results = self.keyword_search.search(query, n_results=20)

        scores = {}
        texts = {}
        metadatas = {}

        # Score vector results
        if vector_results.get('ids') and vector_results['ids'][0]:
            for rank, (cid, text, meta) in enumerate(zip(
                vector_results['ids'][0],
                vector_results['documents'][0],
                vector_results['metadatas'][0]
            )):
                scores[cid] = scores.get(cid, 0) + 1 / (self.rrf_k + rank + 1)
                texts[cid] = text
                metadatas[cid] = meta

        # Score keyword results
        for rank, result in enumerate(keyword_results):
            cid = result['chunk_id']
            scores[cid] = scores.get(cid, 0) + 1 / (self.rrf_k + rank + 1)
            texts[cid] = result['text']

        ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        return [
            {"chunk_id": cid, "text": texts[cid], "rrf_score": score,
             "metadata": metadatas.get(cid, {})}
            for cid, score in ranked[:n_results]
        ]