"""SQLite database layer. Every query that takes a value is parameterized (?)."""
import sqlite3
from contextlib import contextmanager
from datetime import datetime

import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS documents (
    document_id            TEXT PRIMARY KEY,
    document_name          TEXT NOT NULL,
    category               TEXT NOT NULL CHECK (category IN
                           ('Certificate', 'Academic Record', 'Identity Document', 'Other')),
    issuer                 TEXT NOT NULL,
    original_filename      TEXT NOT NULL,
    stored_filename        TEXT NOT NULL UNIQUE,
    sha256_hash            TEXT NOT NULL UNIQUE CHECK (length(sha256_hash) = 64),
    file_size              INTEGER NOT NULL,
    is_demo                INTEGER NOT NULL DEFAULT 0,
    registration_timestamp TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS verification_history (
    verification_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    document_id            TEXT REFERENCES documents(document_id) ON DELETE CASCADE,
    requested_id           TEXT,
    uploaded_filename      TEXT,
    uploaded_hash          TEXT,
    verification_status    TEXT NOT NULL CHECK (verification_status IN
                           ('AUTHENTIC', 'TAMPERED', 'NOT REGISTERED')),
    verification_timestamp TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS settings (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

-- A registered record can never be edited, so its original hash is immutable.
CREATE TRIGGER IF NOT EXISTS documents_are_immutable
BEFORE UPDATE ON documents
BEGIN
    SELECT RAISE(ABORT, 'Registered documents cannot be modified');
END;
"""


def now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


@contextmanager
def connect():
    """Open a connection, commit on success, roll back on error, always close."""
    config.ensure_folders()
    connection = sqlite3.connect(config.DB_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def init_db() -> None:
    with connect() as db:
        db.executescript(SCHEMA)


def _rows(sql: str, params: tuple = ()) -> list[dict]:
    with connect() as db:
        return [dict(row) for row in db.execute(sql, params).fetchall()]


def _one(sql: str, params: tuple = ()) -> dict | None:
    rows = _rows(sql, params)
    return rows[0] if rows else None


# ---------- documents ----------
def insert_document(doc: dict) -> None:
    with connect() as db:
        db.execute(
            """INSERT INTO documents (document_id, document_name, category, issuer,
                   original_filename, stored_filename, sha256_hash, file_size, is_demo,
                   registration_timestamp)
               VALUES (:document_id, :document_name, :category, :issuer,
                   :original_filename, :stored_filename, :sha256_hash, :file_size,
                   :is_demo, :registration_timestamp)""",
            doc,
        )


def get_document(document_id: str) -> dict | None:
    return _one("SELECT * FROM documents WHERE document_id = ?", (document_id,))


def get_document_by_hash(sha256_hash: str) -> dict | None:
    return _one("SELECT * FROM documents WHERE sha256_hash = ?", (sha256_hash,))


def list_documents(search: str = "", limit: int = -1) -> list[dict]:
    # Escape LIKE wildcards so that searching for "%" or "_" works literally.
    term = search.strip().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    pattern = f"%{term}%"
    return _rows(
        """SELECT * FROM documents
           WHERE document_id LIKE ? ESCAPE '\\' OR document_name LIKE ? ESCAPE '\\'
           ORDER BY registration_timestamp DESC, rowid DESC LIMIT ?""",
        (pattern, pattern, limit),
    )


def delete_demo_documents() -> list[dict]:
    """Remove demonstration records only (their history is removed by CASCADE)."""
    demo = _rows("SELECT * FROM documents WHERE is_demo = 1")
    with connect() as db:
        db.execute("DELETE FROM documents WHERE is_demo = 1")
    return demo


# ---------- verification history ----------
def add_history(document_id, requested_id, uploaded_filename, uploaded_hash,
                status, timestamp) -> None:
    with connect() as db:
        db.execute(
            """INSERT INTO verification_history (document_id, requested_id,
                   uploaded_filename, uploaded_hash, verification_status,
                   verification_timestamp)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (document_id, requested_id, uploaded_filename, uploaded_hash, status, timestamp),
        )


def list_history(limit: int = -1) -> list[dict]:
    return _rows(
        """SELECT h.*, COALESCE(h.document_id, h.requested_id) AS shown_id,
                  d.document_name
           FROM verification_history AS h
           LEFT JOIN documents AS d ON d.document_id = h.document_id
           ORDER BY h.verification_id DESC LIMIT ?""",
        (limit,),
    )


# ---------- statistics ----------
def get_statistics() -> dict:
    with connect() as db:
        total = db.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
        verified = db.execute(
            """SELECT COUNT(DISTINCT document_id) FROM verification_history
               WHERE verification_status = 'AUTHENTIC'"""
        ).fetchone()[0]
        counts = dict(db.execute(
            """SELECT verification_status, COUNT(*) FROM verification_history
               GROUP BY verification_status"""
        ).fetchall())
        categories = dict(db.execute(
            "SELECT category, COUNT(*) FROM documents GROUP BY category"
        ).fetchall())
    return {
        "total_documents": total,
        "verified_documents": verified,
        "authentic": counts.get("AUTHENTIC", 0),
        "tampered": counts.get("TAMPERED", 0),
        "not_registered": counts.get("NOT REGISTERED", 0),
        "categories": categories,
    }


# ---------- settings ----------
def get_setting(key: str, default: str = "") -> str:
    row = _one("SELECT value FROM settings WHERE key = ?", (key,))
    return row["value"] if row else default


def set_setting(key: str, value: str) -> None:
    with connect() as db:
        db.execute(
            """INSERT INTO settings (key, value) VALUES (?, ?)
               ON CONFLICT(key) DO UPDATE SET value = excluded.value""",
            (key, value),
        )


def delete_setting(key: str) -> None:
    with connect() as db:
        db.execute("DELETE FROM settings WHERE key = ?", (key,))
