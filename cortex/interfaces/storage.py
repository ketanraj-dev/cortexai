# cortex/interfaces/storage.py

"""
DIP: All storage is behind abstractions.
Why: Today we use SQLite + ChromaDB. Tomorrow it could be
Postgres + Qdrant. No component should know or care which
concrete database is behind these interfaces.
"""

from abc import ABC, abstractmethod
from typing import List, Optional

class DocumentStore(ABC):
    """Interface for document metadata storage"""

    @abstractmethod
    def add_document(self, source_path: str, title: str,
                     file_type: str, chunk_count: int) -> None: pass

    @abstractmethod
    def get_all_documents(self) -> List[dict]: pass

    @abstractmethod
    def get_recent_documents(self, days: int = 7) -> List[dict]: pass

    @abstractmethod
    def get_stale_documents(self, days: int = 30) -> List[dict]: pass

    @abstractmethod
    def update_tags(self, source_path: str, tags: list) -> None: pass

    @abstractmethod
    def update_summary(self, source_path: str, summary: str) -> None: pass

    @abstractmethod
    def get_document_by_title(self, title: str) -> Optional[dict]: pass


class VectorIndex(ABC):
    """Interface for vector similarity search"""

    @abstractmethod
    def add(self, ids: List[str], embeddings: List[List[float]],
            documents: List[str], metadatas: List[dict]) -> None: pass

    @abstractmethod
    def search(self, query_embedding: List[float], n_results: int = 10,
               filter_metadata: Optional[dict] = None) -> dict: pass

    @abstractmethod
    def delete_by_source(self, source_path: str) -> None: pass

    @abstractmethod
    def count(self) -> int: pass

    @abstractmethod
    def get_all(self) -> dict: pass


class ConnectionStore(ABC):
    """Interface for storing discovered connections between documents"""

    @abstractmethod
    def save_connection(self, doc_a: str, doc_b: str,
                       connection_text: str, insight: str, score: int) -> None: pass

    @abstractmethod
    def get_recent_connections(self, days: int = 7) -> List[dict]: pass

    @abstractmethod
    def get_all_connections(self) -> List[dict]: pass


class NoteStore(ABC):
    """Interface for agent-created notes"""

    @abstractmethod
    def save_note(self, title: str, content: str,
                  source_docs: list, note_type: str) -> None: pass

    @abstractmethod
    def get_recent_notes(self, days: int = 7) -> List[dict]: pass