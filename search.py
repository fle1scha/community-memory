import sqlite3

from tags import normalize


TEXT = "text"
IMAGE = "image"
AUDIO = "audio"


CONTENT_QUERIES = {
    TEXT: "SELECT body FROM text_entries WHERE entry_id = ?",
    IMAGE: "SELECT file_path, source FROM image_entries WHERE entry_id = ?",
    AUDIO: "SELECT file_path, duration_seconds FROM audio_entries WHERE entry_id = ?",
}


def find(conn: sqlite3.Connection, tag: str) -> dict | None:
    """Return one random entry carrying this tag, or None if nothing matches."""
    entry = conn.execute(
        """
        SELECT e.id, e.medium, e.created_at
        FROM entries e
        JOIN entry_tags et ON et.entry_id = e.id
        JOIN tags t ON t.id = et.tag_id
        WHERE t.name = ?
        ORDER BY RANDOM()
        LIMIT 1
        """,
        (normalize(tag),),
    ).fetchone()

    if entry is None:
        return None

    entry_id, medium, created_at = entry
    content = conn.execute(CONTENT_QUERIES[medium], (entry_id,)).fetchone()
    tag_rows = conn.execute(
        """
        SELECT t.name
        FROM entry_tags et
        JOIN tags t ON t.id = et.tag_id
        WHERE et.entry_id = ?
        ORDER BY et.rowid
        """,
        (entry_id,),
    ).fetchall()

    return {
        "id": entry_id,
        "medium": medium,
        "created_at": created_at,
        "content": content,
        "tags": [name for (name,) in tag_rows],
    }