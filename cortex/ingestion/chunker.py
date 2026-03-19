# cortex/ingestion/chunker.py

from dataclasses import dataclass, field
from typing import List
from cortex.interfaces.parsing import ParsedDocument

@dataclass
class Chunk:
    text: str
    chunk_id: str
    source_path: str
    section_title: str
    chunk_index: int
    total_chunks: int = 0
    metadata: dict = field(default_factory=dict)

class HierarchicalChunker:
    """
    SRP: Only responsible for splitting documents into chunks.
    Does not embed, store, or process — just chunks.
    
    ARCHITECTURE DECISION:
    Splits by sections first, then paragraphs within sections.
    Preserves logical structure so retrieved chunks are coherent.
    """

    def __init__(self, max_chunk_tokens: int = 512, overlap_tokens: int = 50):
        self.max_chunk_tokens = max_chunk_tokens
        self.overlap_tokens = overlap_tokens

    def chunk(self, document: ParsedDocument) -> List[Chunk]:
        chunks = []
        if document.sections:
            for section in document.sections:
                section_chunks = self._chunk_section(section, document, len(chunks))
                chunks.extend(section_chunks)
        else:
            chunks = self._chunk_by_paragraphs(document.content, "Main", document, 0)

        for i, c in enumerate(chunks):
            c.chunk_index = i
            c.total_chunks = len(chunks)
        return chunks

    def _chunk_section(self, section: dict, doc: ParsedDocument, offset: int) -> List[Chunk]:
        content = section.get('content', '')
        title = section.get('title', 'Untitled')

        if len(content.split()) <= self.max_chunk_tokens:
            return [Chunk(
                text=f"[Section: {title}]\n{content}",
                chunk_id=f"{doc.source_path}::{title}::0",
                source_path=doc.source_path,
                section_title=title,
                chunk_index=offset,
                metadata={"file_type": doc.file_type, **doc.metadata}
            )]
        return self._chunk_by_paragraphs(content, title, doc, offset)

    def _chunk_by_paragraphs(self, content: str, title: str,
                             doc: ParsedDocument, offset: int) -> List[Chunk]:
        paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
        chunks = []
        current_text = ""
        chunk_num = 0

        for para in paragraphs:
            combined = f"{current_text}\n\n{para}" if current_text else para
            if len(combined.split()) > self.max_chunk_tokens and current_text:
                chunks.append(self._make_chunk(current_text, title, doc, offset + chunk_num))
                # Overlap: keep tail of previous chunk
                overlap_words = current_text.split()[-self.overlap_tokens:]
                current_text = " ".join(overlap_words) + "\n\n" + para
                chunk_num += 1
            else:
                current_text = combined

        if current_text.strip():
            chunks.append(self._make_chunk(current_text, title, doc, offset + chunk_num))
        return chunks

    def _make_chunk(self, text: str, title: str, doc: ParsedDocument, index: int) -> Chunk:
        return Chunk(
            text=f"[Section: {title}]\n{text}",
            chunk_id=f"{doc.source_path}::{title}::{index}",
            source_path=doc.source_path,
            section_title=title,
            chunk_index=index,
            metadata={"file_type": doc.file_type, **doc.metadata}
        )