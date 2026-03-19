# cortex/interfaces/retrieval.py

from abc import ABC, abstractmethod
from typing import List

class Retriever(ABC):
    """Interface for document retrieval strategies"""

    @abstractmethod
    def search(self, query: str, query_embedding: List[float],
               n_results: int = 10) -> List[dict]:
        pass