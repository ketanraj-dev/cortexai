# cortex/ingestion/parsers/markdown_parser.py

from pathlib import Path
from typing import List
from cortex.interfaces.parsing import FileParser, ParsedDocument

class MarkdownParser(FileParser):
    """SRP: Only parses Markdown files."""

    @property
    def supported_extensions(self) -> List[str]:
        return ['.md', '.markdown']

    def parse(self, file_path: Path) -> ParsedDocument:
        content = file_path.read_text(encoding='utf-8')
        sections = self._extract_heading_sections(content)
        return ParsedDocument(
            content=content,
            title=file_path.stem,
            source_path=str(file_path),
            file_type="markdown",
            sections=sections
        )

    def _extract_heading_sections(self, content: str) -> List[dict]:
        sections = []
        current = {"title": "Introduction", "content": "", "level": 0}
        for line in content.split('\n'):
            if line.startswith('#'):
                if current["content"].strip():
                    sections.append(current)
                level = len(line) - len(line.lstrip('#'))
                current = {
                    "title": line.lstrip('#').strip(),
                    "content": "",
                    "level": level
                }
            else:
                current["content"] += line + "\n"
        if current["content"].strip():
            sections.append(current)
        return sections