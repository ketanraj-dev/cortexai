# cortex/storage/chroma_vector_index.py

import chromadb
from typing import List, Optional
from cortex.interfaces.storage import VectorIndex

class ChromaVectorIndex(VectorIndex):
    """ChromaDB implementation of VectorIndex"""

    def __init__(self, persist_dir: str = "./data/chromadb"):
        self.client = chromadb.PersistentClient(path=persist_dir)
        self.collection = self.client.get_or_create_collection(
            name="knowledge_base", metadata={"hnsw:space": "cosine"}
        )

    def add(self, ids: List[str], embeddings: List[List[float]],
            documents: List[str], metadatas: List[dict]) -> None:
        self.collection.add(
            ids=ids, embeddings=embeddings,
            documents=documents, metadatas=metadatas
        )

    def search(self, query_embedding: List[float], n_results: int = 10,
               filter_metadata: Optional[dict] = None) -> dict:
        kwargs = {
            "query_embeddings": [query_embedding],
            "n_results": n_results,
            "include": ["documents", "metadatas", "distances"]
        }
        if filter_metadata:
            kwargs["where"] = filter_metadata
        return self.collection.query(**kwargs)

    def delete_by_source(self, source_path: str) -> None:
        self.collection.delete(where={"source": source_path})

    def count(self) -> int:
        return self.collection.count()

    def get_all(self) -> dict:
        return self.collection.get(include=["documents", "metadatas"])