# cortex/agent/memory.py

import sqlite3
from datetime import datetime
from typing import List, Optional
from pathlib import Path

class ConversationMemory:
    """SRP: Only manages conversation history."""

    def __init__(self, db_path: str = "./data/memory.db", max_short_term: int = 10):
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self.db_path = db_path
        self.max_short_term = max_short_term
        self.short_term: list = []
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS conversations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT, user_message TEXT,
                    agent_response TEXT
                )
            """)

    def add(self, user_msg: str, agent_response: str):
        self.short_term.append({"role": "user", "content": user_msg})
        self.short_term.append({"role": "assistant", "content": agent_response})
        if len(self.short_term) > self.max_short_term * 2:
            self.short_term = self.short_term[4:]

        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO conversations (timestamp, user_message, agent_response) VALUES (?, ?, ?)",
                (datetime.now().isoformat(), user_msg, agent_response)
            )

    def get_recent_context(self) -> str:
        if not self.short_term:
            return "No previous conversation."
        lines = []
        for msg in self.short_term[-6:]:
            role = "User" if msg["role"] == "user" else "Cortex"
            lines.append(f"{role}: {msg['content'][:200]}")
        return "\n".join(lines)

    def search_history(self, query: str) -> List[dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute("""
                SELECT user_message, agent_response FROM conversations
                ORDER BY timestamp DESC LIMIT 20
            """).fetchall()
            results = []
            query_lower = query.lower()
            for row in rows:
                if query_lower in row['user_message'].lower() or query_lower in row['agent_response'].lower():
                    results.append({"user": row['user_message'], "agent": row['agent_response']})
            return results[:5]