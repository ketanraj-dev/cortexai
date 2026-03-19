# cortex/agent/tools/write_tool.py

from cortex.interfaces.tools import BaseTool, ToolResult
from cortex.interfaces.storage import NoteStore

class WriteNoteTool(BaseTool):
    @property
    def name(self) -> str: return "write_note"
    @property
    def description(self) -> str: return "Create a new note to save an insight or synthesis"
    @property
    def when_to_use(self) -> str: return "You discovered something worth preserving or user asks to save"

    def __init__(self, note_store: NoteStore):
        self.store = note_store

    def execute(self, input_text: str) -> ToolResult:
        lines = input_text.split('\n', 1)
        title = lines[0].replace('TITLE:', '').strip() if lines else "Agent Note"
        content = lines[1].replace('CONTENT:', '').strip() if len(lines) > 1 else input_text
        self.store.save_note(title=title, content=content, source_docs=[], note_type="agent_insight")
        return ToolResult(success=True, data=f"Note saved: '{title}'")