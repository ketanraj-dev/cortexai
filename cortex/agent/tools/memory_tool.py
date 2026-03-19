# cortex/agent/tools/memory_tool.py

from cortex.interfaces.tools import BaseTool, ToolResult

class RecallConversationTool(BaseTool):
    @property
    def name(self) -> str: return "recall_conversation"
    @property
    def description(self) -> str: return "Recall recent conversation history"
    @property
    def when_to_use(self) -> str: return "Question references something discussed earlier"

    def __init__(self, memory):
        self.memory = memory

    def execute(self, query: str) -> ToolResult:
        history = self.memory.search_history(query)
        if not history:
            return ToolResult(success=False, data="No relevant past conversations found.")
        formatted = "\n---\n".join(
            f"User: {e['user'][:200]}\nCortex: {e['agent'][:200]}" for e in history
        )
        return ToolResult(success=True, data=formatted)