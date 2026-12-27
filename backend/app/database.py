import hashlib
import hmac
import json
import os
import secrets
import sqlite3
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

DB_PATH = Path(os.environ.get(
    "DATABASE_PATH",
    str(Path(tempfile.gettempdir()) / "prelegal.db"),
))

SESSION_MAX_AGE = 7 * 24 * 3600
COOKIE_NAME = "prelegal_session"


@contextmanager
def connect() -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    DB_PATH.unlink(missing_ok=True)
    with connect() as conn:
        conn.executescript("""
            CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now'))
            );
            CREATE TABLE sessions (
                token_hash TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                expires_at INTEGER NOT NULL
            );
            CREATE TABLE saved_documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                document_type TEXT NOT NULL,
                values_json TEXT NOT NULL DEFAULT '{}',
                messages_json TEXT NOT NULL DEFAULT '[]',
                created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')),
                updated_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now'))
            );
        """)


# --- password helpers ---

def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    h = hashlib.scrypt(password.encode(), salt=salt, n=16384, r=8, p=1, dklen=32)
    return f"{salt.hex()}${h.hex()}"


def verify_password(password: str, stored: str) -> bool:
    salt_hex, hash_hex = stored.split("$", 1)
    salt = bytes.fromhex(salt_hex)
    expected = bytes.fromhex(hash_hex)
    h = hashlib.scrypt(password.encode(), salt=salt, n=16384, r=8, p=1, dklen=32)
    return hmac.compare_digest(h, expected)


DUMMY_HASH = hash_password("dummy-for-timing")


# --- session helpers ---

def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


# --- user operations ---

def create_user(name: str, email: str, password: str) -> dict | None:
    pw_hash = hash_password(password)
    with connect() as conn:
        try:
            cursor = conn.execute(
                """INSERT INTO users (name, email, password_hash)
                   VALUES (?, ?, ?)
                   RETURNING id, name, email""",
                (name, email, pw_hash),
            )
            row = cursor.fetchone()
            return {"id": row["id"], "name": row["name"], "email": row["email"]}
        except sqlite3.IntegrityError:
            return None


def get_user_by_email(email: str) -> dict | None:
    with connect() as conn:
        row = conn.execute(
            "SELECT id, name, email, password_hash FROM users WHERE email = ?",
            (email,),
        ).fetchone()
        if row is None:
            return None
        return {
            "id": row["id"],
            "name": row["name"],
            "email": row["email"],
            "password_hash": row["password_hash"],
        }


# --- session operations ---

def create_session(user_id: int) -> str:
    token = secrets.token_urlsafe(32)
    th = hash_token(token)
    expires = int(time.time()) + SESSION_MAX_AGE
    with connect() as conn:
        conn.execute(
            "INSERT INTO sessions (token_hash, user_id, expires_at) VALUES (?, ?, ?)",
            (th, user_id, expires),
        )
    return token


def get_session_user(token: str) -> dict | None:
    th = hash_token(token)
    now = int(time.time())
    with connect() as conn:
        row = conn.execute(
            """SELECT u.id, u.name, u.email
               FROM sessions s JOIN users u ON s.user_id = u.id
               WHERE s.token_hash = ? AND s.expires_at > ?""",
            (th, now),
        ).fetchone()
        if row is None:
            return None
        return {"id": row["id"], "name": row["name"], "email": row["email"]}


def delete_session(token: str) -> None:
    th = hash_token(token)
    with connect() as conn:
        conn.execute("DELETE FROM sessions WHERE token_hash = ?", (th,))


# --- saved document operations ---

def save_document(user_id: int, document_type: str, values: dict, messages: list) -> dict:
    with connect() as conn:
        cursor = conn.execute(
            """INSERT INTO saved_documents (user_id, document_type, values_json, messages_json)
               VALUES (?, ?, ?, ?)
               RETURNING id, document_type, values_json, messages_json, created_at, updated_at""",
            (user_id, document_type, json.dumps(values), json.dumps(messages)),
        )
        row = cursor.fetchone()
        return _doc_row_to_dict(row)


def update_document(user_id: int, doc_id: int, document_type: str, values: dict, messages: list) -> dict | None:
    with connect() as conn:
        cursor = conn.execute(
            """UPDATE saved_documents
               SET document_type = ?, values_json = ?, messages_json = ?,
                   updated_at = strftime('%Y-%m-%dT%H:%M:%SZ','now')
               WHERE id = ? AND user_id = ?
               RETURNING id, document_type, values_json, messages_json, created_at, updated_at""",
            (document_type, json.dumps(values), json.dumps(messages), doc_id, user_id),
        )
        row = cursor.fetchone()
        if row is None:
            return None
        return _doc_row_to_dict(row)


def list_documents(user_id: int) -> list[dict]:
    with connect() as conn:
        rows = conn.execute(
            """SELECT id, document_type, values_json, created_at, updated_at
               FROM saved_documents WHERE user_id = ?
               ORDER BY updated_at DESC, id DESC""",
            (user_id,),
        ).fetchall()
        return [
            {
                "id": row["id"],
                "documentType": row["document_type"],
                "values": json.loads(row["values_json"]),
                "createdAt": row["created_at"],
                "updatedAt": row["updated_at"],
            }
            for row in rows
        ]


def get_document(user_id: int, doc_id: int) -> dict | None:
    with connect() as conn:
        row = conn.execute(
            """SELECT id, document_type, values_json, messages_json, created_at, updated_at
               FROM saved_documents WHERE id = ? AND user_id = ?""",
            (doc_id, user_id),
        ).fetchone()
        if row is None:
            return None
        return _doc_row_to_dict(row)


def _doc_row_to_dict(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "documentType": row["document_type"],
        "values": json.loads(row["values_json"]),
        "messages": json.loads(row["messages_json"]),
        "createdAt": row["created_at"],
        "updatedAt": row["updated_at"],
    }
