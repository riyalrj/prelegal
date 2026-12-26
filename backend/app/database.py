import os
import sqlite3
import tempfile
from pathlib import Path

DB_PATH = Path(os.environ.get(
    "DATABASE_PATH",
    str(Path(tempfile.gettempdir()) / "prelegal.db"),
))


def init_db() -> None:
    DB_PATH.unlink(missing_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            created_at TEXT NOT NULL DEFAULT (datetime('now'))
        )
    """)
    conn.commit()
    conn.close()


def upsert_user(name: str, email: str) -> dict:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    cursor = conn.execute(
        """
        INSERT INTO users (name, email)
        VALUES (?, ?)
        ON CONFLICT(email) DO UPDATE SET name = excluded.name
        RETURNING id, name, email
        """,
        (name, email),
    )
    row = cursor.fetchone()
    conn.commit()
    result = {"id": row["id"], "name": row["name"], "email": row["email"]}
    conn.close()
    return result
