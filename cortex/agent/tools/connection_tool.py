# cortex/agent/tools/connection_tool.py

from cortex.interfaces.tools import BaseTool, ToolResult
from cortex.interfaces.storage import VectorIndex
from cortex.interfaces.llm import TextGenerator, TextEmbedder

class FindConnectionsTool(BaseTool):
    @property
    def name(self) -> str: return "find_connections"
    @property
    def description(self) -> str: return "Find connections between two topics in the knowledge base"
    @property
    def when_to_use(self) -> str: return "User asks how ideas relate or wants to explore relationships"

    def __init__(self, vector_index: VectorIndex,
                 generator: TextGenerator, embedder: TextEmbedder):
        self.vector_index = vector_index
        self.generator = generator
        self.embedder = embedder

    def execute(self, topics: str) -> ToolResult:
        parts = topics.replace(" AND ", ",").split(",")
        if len(parts) < 2:
            return ToolResult(success=False, data="Provide two topics separated by comma or AND.")

        topic_a, topic_b = parts[0].strip(), parts[1].strip()
        chunks_a = self.vector_index.search(self.embedder.embed(topic_a), n_results=3)
        chunks_b = self.vector_index.search(self.embedder.embed(topic_b), n_results=3)

        content_a = "\n".join(chunks_a.get('documents', [[]])[0] or [])[:800]
        content_b = "\n".join(chunks_b.get('documents', [[]])[0] or [])[:800]

        analysis = self.generator.generate(f"""Find connections between these topics.

Topic A ({topic_a}): {content_a}
Topic B ({topic_b}): {content_b}

Identify shared themes, complementary ideas, or contradictions. Be specific.""")

        return ToolResult(success=True, data=analysis)