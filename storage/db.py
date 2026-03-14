import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "tracker.db"

_CREATE_SQL = """
CREATE TABLE IF NOT EXISTS processed_items (
    id           TEXT PRIMARY KEY,
    source       TEXT NOT NULL,
    title        TEXT,
    direction    TEXT,
    confidence   INTEGER,
    processed_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS source_bootstrap (
    source       TEXT PRIMARY KEY,
    bootstrapped INTEGER NOT NULL DEFAULT 0
);
"""


def _conn() -> sqlite3.Connection:
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con


def init() -> None:
    with _conn() as con:
        con.executescript(_CREATE_SQL)


def is_processed(item_id: str) -> bool:
    with _conn() as con:
        row = con.execute(
            "SELECT 1 FROM processed_items WHERE id = ?", (item_id,)
        ).fetchone()
        return row is not None


def mark_processed(item_id: str, source: str, title: str, direction: str = "NEUTRAL", confidence: int = 0) -> None:
    now = datetime.now(timezone.utc).isoformat()
    with _conn() as con:
        con.execute(
            "INSERT OR IGNORE INTO processed_items (id, source, title, direction, confidence, processed_at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (item_id, source, title, direction, confidence, now),
        )


def is_bootstrapped(source: str) -> bool:
    with _conn() as con:
        row = con.execute(
            "SELECT bootstrapped FROM source_bootstrap WHERE source = ?", (source,)
        ).fetchone()
        return bool(row and row["bootstrapped"])


def set_bootstrapped(source: str) -> None:
    with _conn() as con:
        con.execute(
            "INSERT OR REPLACE INTO source_bootstrap (source, bootstrapped) VALUES (?, 1)",
            (source,),
        )


def recent_signals(limit: int = 20) -> list[dict]:
    with _conn() as con:
        rows = con.execute(
            "SELECT * FROM processed_items WHERE direction != 'NEUTRAL' "
            "ORDER BY processed_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]
