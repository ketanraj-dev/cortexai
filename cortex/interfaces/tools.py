# cortex/interfaces/tools.py

"""
OCP: New tools are added by creating new BaseTool subclasses.
The executor never needs to change.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class ToolResult:
    """Standard output from every tool"""
    success: bool
    data: str
    source_documents: List[str] = field(default_factory=list)

class BaseTool(ABC):
    """
    LSP: Any BaseTool subclass works in the executor.
    The executor calls execute() and gets a ToolResult.
    It never needs to know which specific tool it's running.
    """

    @property
    @abstractmethod
    def name(self) -> str: pass

    @property
    @abstractmethod
    def description(self) -> str: pass

    @property
    @abstractmethod
    def when_to_use(self) -> str: pass

    @abstractmethod
    def execute(self, input_text: str) -> ToolResult: pass

    def to_prompt_description(self) -> str:
        return f"- **{self.name}**: {self.description}. Use when: {self.when_to_use}"