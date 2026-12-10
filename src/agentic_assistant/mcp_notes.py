"""Small SQLite note store exposed through MCP tools."""
from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class MCPNotesStore:
    def __init__(self, database_path: str | Path):
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.execute(
                """CREATE TABLE IF NOT EXISTS mcp_notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )"""
            )

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.database_path, timeout=10)
        db.row_factory = sqlite3.Row
        return db

    def add(self, title: str, content: str) -> dict[str, Any]:
        clean_title, clean_content = title.strip(), content.strip()
        if not clean_title or len(clean_title) > 100:
            raise ValueError("title must contain 1 to 100 characters.")
        if not clean_content or len(clean_content) > 4000:
            raise ValueError("content must contain 1 to 4000 characters.")
        created = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with self._connect() as db:
            cursor = db.execute(
                "INSERT INTO mcp_notes(title,content,created_at) VALUES(?,?,?)",
                (clean_title, clean_content, created),
            )
            note_id = int(cursor.lastrowid)
        return {"id": note_id, "title": clean_title, "content": clean_content, "created_at": created}

    def list(self, limit: int = 20) -> list[dict[str, Any]]:
        bounded = max(1, min(int(limit), 100))
        with self._connect() as db:
            rows = db.execute(
                "SELECT id,title,content,created_at FROM mcp_notes ORDER BY id DESC LIMIT ?",
                (bounded,),
            ).fetchall()
        return [dict(row) for row in rows]
