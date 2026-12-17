"""SQLite persistence for the local NovaBank demonstration."""

import sqlite3
from contextlib import contextmanager, closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROLES = {
    "service": ("employee", "Müşteri Hizmetleri"),
    "operations": ("employee", "Operasyon"),
    "reviewer": ("reviewer", "Analiz"),
    "publisher": ("publisher", "Doküman Yönetimi"),
}

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id TEXT PRIMARY KEY, role TEXT NOT NULL, department TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY, document_id TEXT NOT NULL, version INTEGER NOT NULL,
    title TEXT NOT NULL, category TEXT NOT NULL, section TEXT NOT NULL,
    access_level TEXT NOT NULL, effective_date TEXT NOT NULL,
    keywords TEXT NOT NULL, text TEXT NOT NULL, active INTEGER NOT NULL DEFAULT 1,
    UNIQUE(document_id, version)
);
CREATE UNIQUE INDEX IF NOT EXISTS current_document
ON documents(document_id) WHERE active=1;
CREATE TABLE IF NOT EXISTS interactions (
    id TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id),
    category TEXT NOT NULL, status TEXT NOT NULL, response_ms REAL NOT NULL,
    generation_ms REAL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS interaction_time ON interactions(created_at);
CREATE TABLE IF NOT EXISTS sources (
    interaction_id TEXT REFERENCES interactions(id),
    document_pk INTEGER REFERENCES documents(id), score REAL NOT NULL,
    PRIMARY KEY(interaction_id, document_pk)
);
CREATE TABLE IF NOT EXISTS feedback (
    interaction_id TEXT PRIMARY KEY REFERENCES interactions(id),
    rating INTEGER NOT NULL CHECK (rating IN (-1, 1)),
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS audit_logs (
    id INTEGER PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id),
    event_type TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


@contextmanager
def database(path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path, timeout=10)) as conn, conn:
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON")
        yield conn


def initialize(path, documents):
    with database(path) as conn:
        conn.executescript(SCHEMA)
        conn.execute("BEGIN IMMEDIATE")
        for name, (role, dept) in ROLES.items():
            conn.execute("INSERT OR IGNORE INTO users VALUES (?, ?, ?)", (name, role, dept))
        if not conn.execute("SELECT 1 FROM documents LIMIT 1").fetchone():
            for doc in documents:
                publish(conn, doc)


def eligible(conn, user):
    scope = "operations" if user == "operations" else "internal"
    return [dict(row) for row in conn.execute("""
        SELECT * FROM documents WHERE active=1 AND effective_date<=date('now')
        AND access_level IN ('internal', :scope) ORDER BY document_id
    """, {"scope": scope})]


def publish(conn, doc):
    params = doc.model_dump(mode="json")
    params["keywords"] = "\n".join(doc.keywords)
    existing = conn.execute("""
        SELECT MAX(version) FROM documents WHERE document_id=:document_id
    """, params).fetchone()[0]
    if existing and existing >= doc.version:
        raise ValueError("Version must increase")
    conn.execute("UPDATE documents SET active=0 WHERE document_id=:document_id", params)
    conn.execute("""
        INSERT INTO documents(document_id, version, title, category, section,
            access_level, effective_date, keywords, text)
        VALUES (:document_id,:version,:title,:category,:section,:access_level,
            :effective_date,:keywords,:text)
    """, params)
    conn.execute("INSERT INTO audit_logs(user_id,event_type) VALUES (?,?)",
                         ("publisher", f"publish:{doc.document_id}:v{doc.version}"))
