# cortex/agent/tools/document_tool.py

from cortex.interfaces.tools import BaseTool, ToolResult
from cortex.interfaces.storage import DocumentStore, VectorIndex
from cortex.interfaces.llm import TextGenerator, TextEmbedder

class ListRecentDocumentsTool(BaseTool):
    @property
    def name(self) -> str: return "list_recent_documents"
    @property
    def description(self) -> str: return "Get documents added in the last N days"
    @property
    def when_to_use(self) -> str: return "Question is about recent activity or what's new"

    def __init__(self, document_store: DocumentStore):
        self.store = document_store

    def execute(self, input_text: str) -> ToolResult:
        try:
            days = int(input_text.strip())
        except ValueError:
            days = 7
        docs = self.store.get_recent_documents(days=days)
        if not docs:
            return ToolResult(success=False, data=f"No documents in last {days} days.")
        formatted = "\n".join(f"- {d['title']} ({d['file_type']}) — Tags: {d.get('tags', '[]')}" for d in docs)
        return ToolResult(success=True, data=f"Recent documents ({days} days):\n{formatted}",
                         source_documents=[d['source_path'] for d in docs])


class GetDocumentSummaryTool(BaseTool):
    @property
    def name(self) -> str: return "get_document_summary"
    @property
    def description(self) -> str: return "Get a detailed summary of a specific document"
    @property
    def when_to_use(self) -> str: return "You need deeper detail about one specific document"

    def __init__(self, document_store: DocumentStore,
                 vector_index: VectorIndex,
                 generator: TextGenerator,
                 embedder: TextEmbedder):
        self.store = document_store
        self.vector_index = vector_index
        self.generator = generator
        self.embedder = embedder

    def execute(self, title: str) -> ToolResult:
        doc = self.store.get_document_by_title(title.strip())
        if not doc:
            return ToolResult(success=False, data=f"Document '{title}' not found.")
        if doc.get('summary'):
            return ToolResult(success=True, data=doc['summary'],
                            source_documents=[doc['source_path']])

        embedding = self.embedder.embed(doc['title'])
        chunks = self.vector_index.search(embedding, n_results=10,
                                          filter_metadata={"source": doc['source_path']})
        if chunks.get('documents') and chunks['documents'][0]:
            content = "\n".join(chunks['documents'][0])
            summary = self.generator.generate(f"Summarize concisely:\n\n{content[:3000]}")
            self.store.update_summary(doc['source_path'], summary)
            return ToolResult(success=True, data=summary,
                            source_documents=[doc['source_path']])
        return ToolResult(success=False, data="Could not retrieve document content.")