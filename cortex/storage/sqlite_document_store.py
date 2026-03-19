# cortex/storage/sqlite_document_store.py

import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import List, Optional
from cortex.interfaces.storage import DocumentStore

class SQLiteDocumentStore(DocumentStore):
    """
    DIP: This is a CONCRETE implementation of DocumentStore.
    The rest of the app depends on DocumentStore (abstract),
    never on SQLiteDocumentStore directly.
    Swapping to Postgres means creating PostgresDocumentStore
    and changing one line in main.py.
    """

    def __init__(self, db_path: str = "./data/metadata.db"):
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS documents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source_path TEXT UNIQUE,
                    title TEXT,
                    file_type TEXT,
                    chunk_count INTEGER,
                    tags TEXT DEFAULT '[]',
                    summary TEXT DEFAULT '',
                    ingested_at TEXT,
                    last_accessed TEXT,
                    access_count INTEGER DEFAULT 0
                )
            """)

    def add_document(self, source_path: str, title: str,
                     file_type: str, chunk_count: int) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT OR REPLACE INTO documents
                (source_path, title, file_type, chunk_count, ingested_at)
                VALUES (?, ?, ?, ?, ?)
            """, (source_path, title, file_type, chunk_count, datetime.now().isoformat()))

    def get_all_documents(self) -> List[dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute("SELECT * FROM documents ORDER BY ingested_at DESC").fetchall()
            return [dict(row) for row in rows]

    def get_recent_documents(self, days: int = 7) -> List[dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                "SELECT * FROM documents WHERE ingested_at >= datetime('now', ?) ORDER BY ingested_at DESC",
                (f'-{days} days',)
            ).fetchall()
            return [dict(row) for row in rows]

    def get_stale_documents(self, days: int = 30) -> List[dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute("""
                SELECT * FROM documents
                WHERE last_accessed IS NULL OR last_accessed <= datetime('now', ?)
                ORDER BY last_accessed ASC LIMIT 10
            """, (f'-{days} days',)).fetchall()
            return [dict(row) for row in rows]

    def update_tags(self, source_path: str, tags: list) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "UPDATE documents SET tags = ? WHERE source_path = ?",
                (json.dumps(tags), source_path)
            )

    def update_summary(self, source_path: str, summary: str) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "UPDATE documents SET summary = ? WHERE source_path = ?",
                (summary, source_path)
            )

    def get_document_by_title(self, title: str) -> Optional[dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            row = conn.execute(
                "SELECT * FROM documents WHERE LOWER(title) LIKE ?",
                (f'%{title.lower()}%',)
            ).fetchone()
            return dict(row) if row else None