import sqlite3
import json
from contextlib import contextmanager

from config import DB_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS matches (
    id INTEGER PRIMARY KEY,
    home TEXT,
    away TEXT,
    tournament TEXT,
    start_timestamp INTEGER,
    raw_json TEXT,
    fetched_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS analyses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    match_id INTEGER,
    content TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(match_id) REFERENCES matches(id)
);
"""


@contextmanager
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    with get_connection() as conn:
        conn.executescript(SCHEMA)


def save_match(match: dict):
    with get_connection() as conn:
        conn.execute(
            """INSERT OR REPLACE INTO matches (id, home, away, tournament, start_timestamp, raw_json)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (
                match["id"],
                match.get("home"),
                match.get("away"),
                match.get("tournament"),
                match.get("start_timestamp"),
                json.dumps(match, ensure_ascii=False),
            ),
        )


def save_analysis(match_id: int, content: str):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO analyses (match_id, content) VALUES (?, ?)",
            (match_id, content),
        )


def get_recent_analyses(limit: int = 20) -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            """SELECT a.id, a.match_id, m.home, m.away, a.content, a.created_at
               FROM analyses a JOIN matches m ON m.id = a.match_id
               ORDER BY a.created_at DESC LIMIT ?""",
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]
