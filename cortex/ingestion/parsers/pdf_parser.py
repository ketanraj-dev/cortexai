# cortex/ingestion/parsers/pdf_parser.py

from pathlib import Path
from typing import List
from cortex.interfaces.parsing import FileParser, ParsedDocument

class PdfParser(FileParser):
    """SRP: Only parses PDF files. Nothing else."""

    @property
    def supported_extensions(self) -> List[str]:
        return ['.pdf']

    def parse(self, file_path: Path) -> ParsedDocument:
        import fitz
        doc = fitz.open(str(file_path))
        pages = [page.get_text() for page in doc]
        content = "\n\n".join(pages)
        return ParsedDocument(
            content=content,
            title=file_path.stem,
            source_path=str(file_path),
            file_type="pdf",
            metadata={"pages": len(doc)},
            sections=self._extract_sections(content)
        )

    def _extract_sections(self, content: str) -> List[dict]:
        """Heuristic section extraction for PDFs"""
        lines = content.split('\n')
        sections = []
        current = {"title": "Main", "content": ""}
        for line in lines:
            stripped = line.strip()
            if (stripped and len(stripped) < 80
                and not stripped.endswith('.')
                and stripped[0].isupper()
                and len(stripped.split()) < 10):
                if current["content"].strip():
                    sections.append(current)
                current = {"title": stripped, "content": ""}
            else:
                current["content"] += line + "\n"
        if current["content"].strip():
            sections.append(current)
        return sections