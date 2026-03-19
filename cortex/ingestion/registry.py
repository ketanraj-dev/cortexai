# cortex/ingestion/registry.py

"""
OCP IN ACTION:
Adding a new file type (e.g., .epub, .csv) requires:
1. Create a new FileParser subclass
2. Register it: registry.register(EpubParser())

You NEVER modify ParserRegistry or any existing parser.
The system is open for extension, closed for modification.
"""

from pathlib import Path
from cortex.interfaces.parsing import FileParser, ParsedDocument

class ParserRegistry:
    def __init__(self):
        self._parsers: dict[str, FileParser] = {}

    def register(self, parser: FileParser) -> None:
        """Register a parser for its supported extensions"""
        for ext in parser.supported_extensions:
            self._parsers[ext.lower()] = parser

    def parse(self, file_path: Path) -> ParsedDocument:
        """Route to the correct parser based on file extension"""
        ext = file_path.suffix.lower()
        if ext not in self._parsers:
            raise ValueError(
                f"No parser registered for '{ext}'. "
                f"Supported: {', '.join(self.supported_extensions)}"
            )
        return self._parsers[ext].parse(file_path)

    @property
    def supported_extensions(self) -> set:
        return set(self._parsers.keys())

    def has_parser(self, extension: str) -> bool:
        return extension.lower() in self._parsers