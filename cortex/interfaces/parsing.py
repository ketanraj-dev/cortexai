# cortex/interfaces/parsing.py

"""
OCP + LSP: Parser interface that lets us add new file types
without modifying any existing code.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List
from pathlib import Path

@dataclass
class ParsedDocument:
    """Standard output from every parser"""
    content: str
    title: str
    source_path: str
    file_type: str
    metadata: dict = field(default_factory=dict)
    sections: List[dict] = field(default_factory=list)


class FileParser(ABC):
    """
    LSP: Any FileParser subclass can be used wherever
    FileParser is expected. They all take a path, return
    a ParsedDocument.
    """

    @property
    @abstractmethod
    def supported_extensions(self) -> List[str]:
        """Which file extensions this parser handles"""
        pass

    @abstractmethod
    def parse(self, file_path: Path) -> ParsedDocument:
        """Parse a file and return structured content"""
        pass