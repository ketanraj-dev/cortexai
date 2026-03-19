# cortex/storage/sqlite_connection_store.py

import sqlite3
from datetime import datetime
from typing import List
from cortex.interfaces.storage import ConnectionStore, NoteStore

class SQLiteConnectionStore(ConnectionStore):
    def __init__(self, db_path: str = "./data/metadata.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS connections (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    doc_a TEXT, doc_b TEXT,
                    connection_text TEXT, insight TEXT,
                    score INTEGER, discovered_at TEXT,
                    UNIQUE(doc_a, doc_b)
                )
            """)

    def save_connection(self, doc_a: str, doc_b: str,
                       connection_text: str, insight: str, score: int) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT OR REPLACE INTO connections
                (doc_a, doc_b, connection_text, insight, score, discovered_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (doc_a, doc_b, connection_text, insight, score, datetime.now().isoformat()))

    def get_recent_connections(self, days: int = 7) -> List[dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                "SELECT * FROM connections WHERE discovered_at >= datetime('now', ?) ORDER BY score DESC",
                (f'-{days} days',)
            ).fetchall()
            return [dict(row) for row in rows]

    def get_all_connections(self) -> List[dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute("SELECT * FROM connections ORDER BY score DESC").fetchall()
            return [dict(row) for row in rows]


class SQLiteNoteStore(NoteStore):
    def __init__(self, db_path: str = "./data/metadata.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS agent_notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT, content TEXT,
                    source_documents TEXT, note_type TEXT,
                    created_at TEXT
                )
            """)

    def save_note(self, title: str, content: str,
                  source_docs: list, note_type: str) -> None:
        import json
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT INTO agent_notes (title, content, source_documents, note_type, created_at)
                VALUES (?, ?, ?, ?, ?)
            """, (title, content, json.dumps(source_docs), note_type, datetime.now().isoformat()))

    def get_recent_notes(self, days: int = 7) -> List[dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                "SELECT * FROM agent_notes WHERE created_at >= datetime('now', ?) ORDER BY created_at DESC",
                (f'-{days} days',)
            ).fetchall()
            return [dict(row) for row in rows]