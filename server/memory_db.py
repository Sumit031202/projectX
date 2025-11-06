# server/memory_db.py
import sqlite3
import time
from typing import List, Dict, Any
from pathlib import Path

# Resolve storage path relative to this file, so it works whether you start uvicorn
# from project root or from server/ directory.
BASE_DIR = Path(__file__).resolve().parent
STORAGE_DIR = (BASE_DIR.parent / "storage")
STORAGE_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = STORAGE_DIR / "memories.sqlite"

def _conn():
    # sqlite3 accepts a string path
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = _conn()
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS memories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        type TEXT NOT NULL,
        key TEXT,
        value TEXT NOT NULL,
        tags TEXT,
        created_at INTEGER NOT NULL,
        updated_at INTEGER NOT NULL
    );
    """)
    conn.commit()
    conn.close()

def add_memory(type_: str, value: str, key: str = None, tags: str | None = None) -> int:
    ts = int(time.time())
    conn = _conn()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO memories (type, key, value, tags, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
        (type_, key, value, tags, ts, ts),
    )
    conn.commit()
    rowid = cur.lastrowid
    conn.close()
    return rowid

def list_memories(type_: str | None = None, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
    conn = _conn()
    cur = conn.cursor()
    if type_:
        cur.execute("SELECT * FROM memories WHERE type = ? ORDER BY updated_at DESC LIMIT ? OFFSET ?", (type_, limit, offset))
    else:
        cur.execute("SELECT * FROM memories ORDER BY updated_at DESC LIMIT ? OFFSET ?", (limit, offset))
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_memory(mem_id: int) -> Dict[str, Any] | None:
    conn = _conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM memories WHERE id = ?", (mem_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None

def delete_memory(mem_id: int) -> bool:
    conn = _conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM memories WHERE id = ?", (mem_id,))
    conn.commit()
    deleted = cur.rowcount > 0
    conn.close()
    return deleted
