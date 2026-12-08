"""
SQLite database layer for HeartSense.
Replaces the previous Excel-based storage.
"""
import os
import sqlite3
from contextlib import contextmanager

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH  = os.path.join(BASE_DIR, "database", "heartsense.db")

# ── Connection helper ──────────────────────────────────────────────────────────

@contextmanager
def get_db():
    """Yield a thread-local SQLite connection with row_factory set."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row          # rows behave like dicts
    conn.execute("PRAGMA journal_mode=WAL") # safe for concurrent access
    conn.execute("PRAGMA foreign_keys=ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

# ── Schema ─────────────────────────────────────────────────────────────────────

_SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT    NOT NULL,
    email       TEXT    NOT NULL UNIQUE,
    password    TEXT    NOT NULL,
    created_at  TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS predictions (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id        INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    patient_name   TEXT,
    age            REAL,
    gender         INTEGER,
    height         REAL,
    weight         REAL,
    ap_hi          REAL,
    ap_lo          REAL,
    cholesterol    INTEGER,
    gluc           INTEGER,
    smoke          INTEGER,
    alco           INTEGER,
    active         INTEGER,
    bmi            REAL,
    health_score   INTEGER,
    overall_result TEXT,
    created_at     TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_predictions_user  ON predictions(user_id);
CREATE INDEX IF NOT EXISTS idx_predictions_date  ON predictions(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_users_email       ON users(email);
"""

def init_db():
    """Create tables if they don't exist; safe to call on every startup."""
    with get_db() as conn:
        conn.executescript(_SCHEMA)
    print(f"SQLite DB ready → {DB_PATH}")
