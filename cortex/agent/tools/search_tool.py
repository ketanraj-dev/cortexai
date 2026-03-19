# cortex/agent/tools/search_tool.py

from cortex.interfaces.tools import BaseTool, ToolResult
from cortex.interfaces.llm import TextEmbedder
from cortex.interfaces.retrieval import Retriever

class SearchKnowledgeTool(BaseTool):
    """
    DIP: Depends on Retriever and TextEmbedder interfaces.
    Doesn't know if retrieval is vector-only, hybrid, or hybrid+rerank.
    """

    @property
    def name(self) -> str: return "search_knowledge"
    @property
    def description(self) -> str: return "Search the knowledge base using semantic and keyword search"
    @property
    def when_to_use(self) -> str: return "You need to find information or answer a factual question"

    def __init__(self, retriever: Retriever, embedder: TextEmbedder):
        self.retriever = retriever
        self.embedder = embedder

    def execute(self, query: str) -> ToolResult:
        embedding = self.embedder.embed(query)
        results = self.retriever.search(query, embedding, n_results=5)
        if not results:
            return ToolResult(success=False, data="No results found.")

        formatted = []
        sources = []
        for r in results:
            source = r.get('metadata', {}).get('source', r['chunk_id'].split('::')[0])
            formatted.append(f"[Source: {source}]\n{r['text'][:400]}")
            sources.append(source)
        return ToolResult(
            success=True,
            data="\n\n---\n\n".join(formatted),
            source_documents=list(set(sources))
        )