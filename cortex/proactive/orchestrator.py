# cortex/proactive/orchestrator.py

"""
SRP: The orchestrator ONLY coordinates proactive services.
Each service (summarizer, tagger, detector, discovery) has its own class.
The orchestrator calls them in order and manages notifications.

This is the fix for the original monolithic ProactiveIngestionAgent
that violated SRP by doing 5+ things in one class.
"""

import logging
from typing import List
from cortex.interfaces.parsing import ParsedDocument
from cortex.interfaces.storage import DocumentStore, NoteStore
from cortex.proactive.summarizer import DocumentSummarizer
from cortex.proactive.tagger import AutoTagger
from cortex.proactive.contradiction_detector import ContradictionDetector

@dataclass
class Notification:
    type: str       # "connection" | "contradiction" | "suggestion"
    message: str

class IngestionOrchestrator:
    def __init__(self, summarizer: DocumentSummarizer,
                 tagger: AutoTagger,
                 contradiction_detector: ContradictionDetector,
                 document_store: DocumentStore,
                 note_store: NoteStore):
        self.summarizer = summarizer
        self.tagger = tagger
        self.detector = contradiction_detector
        self.store = document_store
        self.note_store = note_store
        self.notifications: List[Notification] = []
        self.logger = logging.getLogger("cortex.proactive")

    def on_new_document(self, document: ParsedDocument):
        self.logger.info(f"Proactive analysis: {document.title}")

        # Step 1: Summarize (delegated to DocumentSummarizer)
        summary = self.summarizer.summarize(document)
        self.store.update_summary(document.source_path, summary)

        # Step 2: Tag (delegated to AutoTagger)
        tags = self.tagger.tag(document.title, summary, document.content[:1500])
        self.store.update_tags(document.source_path, tags)

        # Step 3: Check contradictions (delegated to ContradictionDetector)
        contradictions = self.detector.detect(document.content, document.title)
        for c in contradictions:
            self.notifications.append(Notification(
                type="contradiction",
                message=f"'{document.title}' may contradict '{c['existing_source']}': {c['detail']}"
            ))
            # Auto-create a note about the contradiction
            self.note_store.save_note(
                title=f"Contradiction: {document.title}",
                content=f"Potential conflict with {c['existing_source']}: {c['detail']}",
                source_docs=[document.source_path],
                note_type="auto_contradiction"
            )

        self.logger.info(f"Analysis complete. {len(contradictions)} contradictions found.")

    def get_notifications(self) -> List[Notification]:
        pending = self.notifications.copy()
        self.notifications.clear()
        return pending