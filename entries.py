
import sqlite3

import tags
from search import AUDIO, IMAGE, TEXT


def _add_entry(conn: sqlite3.Connection, medium: str, tag_names: list[str]) -> int:
    entry_id = conn.execute(
        "INSERT INTO entries (medium) VALUES (?)", (medium,)
    ).lastrowid
    for name in tag_names:
        conn.execute(
            "INSERT OR IGNORE INTO entry_tags (entry_id, tag_id) VALUES (?, ?)",
            (entry_id, tags.get_or_create(conn, name)),
        )
    return entry_id


def add_text(conn: sqlite3.Connection, body: str, tag_names: list[str]) -> int:
    """Save a text entry with its tags. All of it is saved, or none of it."""
    with conn:
        entry_id = _add_entry(conn, TEXT, tag_names)
        conn.execute(
            "INSERT INTO text_entries (entry_id, body) VALUES (?, ?)",
            (entry_id, body),
        )
    return entry_id


def add_image(
    conn: sqlite3.Connection, file_path: str, source: str, tag_names: list[str]
) -> int:
    with conn:
        entry_id = _add_entry(conn, IMAGE, tag_names)
        conn.execute(
            "INSERT INTO image_entries (entry_id, file_path, source) VALUES (?, ?, ?)",
            (entry_id, file_path, source),
        )
    return entry_id


def add_audio(
    conn: sqlite3.Connection,
    file_path: str,
    duration_seconds: float,
    tag_names: list[str],
) -> int:
    with conn:
        entry_id = _add_entry(conn, AUDIO, tag_names)
        conn.execute(
            "INSERT INTO audio_entries (entry_id, file_path, duration_seconds) "
            "VALUES (?, ?, ?)",
            (entry_id, file_path, duration_seconds),
        )
    return entry_id
