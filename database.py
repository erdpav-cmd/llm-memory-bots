import os
import sqlite3

DB_DIR = "data"
DB_PATH = os.path.join(DB_DIR, "nemo_memory.db")

os.makedirs(DB_DIR, exist_ok=True)


def _get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _init_db() -> None:
    with _get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS history (
                user_id INTEGER,
                role TEXT,
                content TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.commit()


_init_db()


def save_message(user_id: int, role: str, content: str) -> None:
    with _get_connection() as conn:
        conn.execute(
            "INSERT INTO history (user_id, role, content) VALUES (?, ?, ?)",
            (user_id, role, content),
        )
        conn.commit()


def load_history(user_id: int, limit: int = 40) -> list[dict]:
    with _get_connection() as conn:
        rows = conn.execute(
            """
            SELECT role, content FROM (
                SELECT role, content, created_at, rowid
                FROM history
                WHERE user_id = ?
                ORDER BY created_at DESC, rowid DESC
                LIMIT ?
            ) AS recent
            ORDER BY created_at ASC, rowid ASC
            """,
            (user_id, limit),
        ).fetchall()
    return [{"role": row["role"], "content": row["content"]} for row in rows]


def clear_history(user_id: int) -> None:
    with _get_connection() as conn:
        conn.execute("DELETE FROM history WHERE user_id = ?", (user_id,))
        conn.commit()
