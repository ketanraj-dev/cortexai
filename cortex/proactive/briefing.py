# cortex/proactive/briefing.py

from cortex.interfaces.llm import TextGenerator
from cortex.interfaces.storage import DocumentStore, ConnectionStore, NoteStore

class BriefingGenerator:
    """SRP: Only generates daily briefings."""

    def __init__(self, generator: TextGenerator, document_store: DocumentStore,
                 connection_store: ConnectionStore, note_store: NoteStore):
        self.generator = generator
        self.documents = document_store
        self.connections = connection_store
        self.notes = note_store

    def generate(self) -> str:
        recent = self.documents.get_recent_documents(days=7)
        stale = self.documents.get_stale_documents(days=30)
        connections = self.connections.get_recent_connections(days=7)
        notes = self.notes.get_recent_notes(days=7)

        prompt = f"""Generate a brief, friendly knowledge briefing (150 words max).

Recently added ({len(recent)} docs):
{chr(10).join(f"- {d['title']} [{d['file_type']}]" for d in recent[:8])}

Connections found:
{chr(10).join(f"- {c['doc_a']} ↔ {c['doc_b']}: {c['connection_text']}" for c in connections[:3]) or "None"}

Auto-created notes:
{chr(10).join(f"- {n['title']}" for n in notes[:3]) or "None"}

Stale notes (30+ days):
{chr(10).join(f"- {d['title']}" for d in stale[:3]) or "None"}

Be conversational, highlight interesting connections, suggest one stale note to revisit."""

        return self.generator.generate(prompt)