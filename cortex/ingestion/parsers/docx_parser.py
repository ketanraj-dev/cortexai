# cortex/ingestion/parsers/docx_parser.py

from pathlib import Path
from typing import List
from cortex.interfaces.parsing import FileParser, ParsedDocument

class DocxParser(FileParser):
    @property
    def supported_extensions(self) -> List[str]:
        return ['.docx']

    def parse(self, file_path: Path) -> ParsedDocument:
        from docx import Document
        doc = Document(str(file_path))
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        content = "\n\n".join(paragraphs)
        return ParsedDocument(
            content=content,
            title=file_path.stem,
            source_path=str(file_path),
            file_type="docx",
            sections=[]
        )