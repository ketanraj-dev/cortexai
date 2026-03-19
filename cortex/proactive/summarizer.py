# cortex/proactive/summarizer.py

from cortex.interfaces.llm import TextGenerator
from cortex.interfaces.parsing import ParsedDocument

class DocumentSummarizer:
    """SRP: Only summarizes documents. Nothing else."""

    def __init__(self, generator: TextGenerator):
        self.generator = generator

    def summarize(self, document: ParsedDocument) -> str:
        return self.generator.generate(
            f"Summarize in 2-3 sentences. Focus on key takeaways.\n\n"
            f"Title: {document.title}\nContent: {document.content[:3000]}"
        )