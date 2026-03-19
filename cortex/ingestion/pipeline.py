# cortex/ingestion/pipeline.py

"""
SRP: Pipeline only coordinates ingestion.
Parsing is delegated to ParserRegistry.
Chunking is delegated to HierarchicalChunker.
Embedding is delegated to TextEmbedder.
Storage is delegated to VectorIndex + DocumentStore.
"""

import logging
from pathlib import Path
from cortex.interfaces.llm import TextEmbedder
from cortex.interfaces.storage import VectorIndex, DocumentStore
from cortex.ingestion.registry import ParserRegistry
from cortex.ingestion.chunker import HierarchicalChunker

class IngestionPipeline:
    def __init__(self, parser_registry: ParserRegistry,
                 chunker: HierarchicalChunker,
                 embedder: TextEmbedder,
                 vector_index: VectorIndex,
                 document_store: DocumentStore):
        self.parser = parser_registry
        self.chunker = chunker
        self.embedder = embedder
        self.vector_index = vector_index
        self.document_store = document_store
        self.logger = logging.getLogger("cortex.ingestion")

    def ingest(self, file_path: Path):
        """Parse → chunk → embed → store a single file"""
        self.logger.info(f"Ingesting: {file_path.name}")

        document = self.parser.parse(file_path)
        chunks = self.chunker.chunk(document)
        embeddings = self.embedder.embed_batch([c.text for c in chunks])

        self.vector_index.add(
            ids=[c.chunk_id for c in chunks],
            embeddings=embeddings,
            documents=[c.text for c in chunks],
            metadatas=[{
                "source": c.source_path,
                "section": c.section_title,
                "chunk_index": c.chunk_index,
                "file_type": c.metadata.get("file_type", "unknown")
            } for c in chunks]
        )

        self.document_store.add_document(
            source_path=str(file_path),
            title=document.title,
            file_type=document.file_type,
            chunk_count=len(chunks)
        )

        self.logger.info(f"Ingested {len(chunks)} chunks from {file_path.name}")
        return document

    def reingest(self, file_path: Path):
        """Re-ingest a modified file"""
        self.vector_index.delete_by_source(str(file_path))
        return self.ingest(file_path)