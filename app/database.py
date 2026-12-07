import sqlite3
from pathlib import Path
from typing import Any


class Database:
    def __init__(self, path: str):
        self.path = path
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self._init()

    def _connect(self):
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        return connection

    def _init(self):
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS room_drafts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    players INTEGER NOT NULL,
                    impostors INTEGER NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
            """)

    def add_room(self, players: int, impostors: int) -> int:
        if not 4 <= players <= 20:
            raise ValueError("players must be between 4 and 20")
        if not 1 <= impostors < players:
            raise ValueError("impostors must be at least 1 and fewer than players")
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT INTO room_drafts(players, impostors) VALUES (?, ?)",
                (players, impostors),
            )
            return int(cursor.lastrowid)

    def list_rooms(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, players, impostors, created_at FROM room_drafts ORDER BY id DESC"
            ).fetchall()
            return [dict(row) for row in rows]

    def delete_room(self, room_id: int) -> bool:
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM room_drafts WHERE id = ?", (room_id,))
            return cursor.rowcount > 0

    def count(self) -> int:
        with self._connect() as conn:
            return int(conn.execute("SELECT COUNT(*) FROM room_drafts").fetchone()[0])
