# cortex/ingestion/parsers/text_parser.py

from pathlib import Path
from typing import List
from cortex.interfaces.parsing import FileParser, ParsedDocument

class TextParser(FileParser):
    @property
    def supported_extensions(self) -> List[str]:
        return ['.txt']

    def parse(self, file_path: Path) -> ParsedDocument:
        content = file_path.read_text(encoding='utf-8')
        return ParsedDocument(
            content=content,
            title=file_path.stem,
            source_path=str(file_path),
            file_type="text",
            sections=[]
        )