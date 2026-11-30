
import sqlite3


def normalize(name: str) -> str:
    """The one place tag text is cleaned: trimmed and lower-cased."""
    name = name.strip().lower()
    if not name:
        raise ValueError("tag cannot be empty")
    return name


def get_or_create(conn: sqlite3.Connection, name: str) -> int:
    """Return the id of a tag, creating it if it doesn't exist yet."""
    name = normalize(name)
    conn.execute("INSERT OR IGNORE INTO tags (name) VALUES (?)", (name,))
    return conn.execute("SELECT id FROM tags WHERE name = ?", (name,)).fetchone()[0]
