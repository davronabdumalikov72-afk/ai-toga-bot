"""SQLite asosidagi suhbat tarixi. Bot qayta ishga tushsa ham tarix saqlanadi."""
import sqlite3
import time
from contextlib import closing


class Storage:
    def __init__(self, path: str = "toga.db"):
        self.path = path
        self._init()

    def _connect(self) -> sqlite3.Connection:
        # Har chaqiruvga alohida ulanish: asyncio.to_thread bilan xavfsiz.
        return sqlite3.connect(self.path, timeout=10)

    def _init(self) -> None:
        with closing(self._connect()) as conn, conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at REAL NOT NULL
                )
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_messages_user ON messages(user_id, id)"
            )

    def add_message(self, user_id: int, role: str, content: str) -> None:
        with closing(self._connect()) as conn, conn:
            conn.execute(
                "INSERT INTO messages (user_id, role, content, created_at) VALUES (?, ?, ?, ?)",
                (user_id, role, content, time.time()),
            )

    def get_history(self, user_id: int, limit: int = 20) -> list[dict]:
        """Oxirgi `limit` ta xabarni eskidan yangiga qarab qaytaradi."""
        with closing(self._connect()) as conn:
            rows = conn.execute(
                "SELECT role, content FROM messages WHERE user_id = ? ORDER BY id DESC LIMIT ?",
                (user_id, limit),
            ).fetchall()
        return [{"role": r, "content": c} for r, c in reversed(rows)]

    def clear_history(self, user_id: int) -> None:
        with closing(self._connect()) as conn, conn:
            conn.execute("DELETE FROM messages WHERE user_id = ?", (user_id,))

    def prune(self, user_id: int, keep: int = 20) -> None:
        """Eski xabarlarni o'chirib, faqat oxirgi `keep` tasini qoldiradi."""
        with closing(self._connect()) as conn, conn:
            conn.execute(
                """
                DELETE FROM messages
                WHERE user_id = ? AND id NOT IN (
                    SELECT id FROM messages WHERE user_id = ? ORDER BY id DESC LIMIT ?
                )
                """,
                (user_id, user_id, keep),
            )

    def stats(self) -> dict:
        with closing(self._connect()) as conn:
            users, total = conn.execute(
                "SELECT COUNT(DISTINCT user_id), COUNT(*) FROM messages"
            ).fetchone()
        return {"users": users, "messages": total}
