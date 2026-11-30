CREATE TABLE entries (
  id         INTEGER PRIMARY KEY,
  medium     TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE tags (
  id   INTEGER PRIMARY KEY,
  name TEXT NOT NULL UNIQUE
);

CREATE TABLE entry_tags (
  entry_id INTEGER NOT NULL REFERENCES entries(id) ON DELETE CASCADE,
  tag_id   INTEGER NOT NULL REFERENCES tags(id),
  PRIMARY KEY (entry_id, tag_id)
);

CREATE TABLE text_entries (
  entry_id INTEGER PRIMARY KEY REFERENCES entries(id) ON DELETE CASCADE,
  body     TEXT NOT NULL
);

CREATE TABLE image_entries (
  entry_id  INTEGER PRIMARY KEY REFERENCES entries(id) ON DELETE CASCADE,
  file_path TEXT NOT NULL,
  source    TEXT
);

CREATE TABLE audio_entries (
  entry_id         INTEGER PRIMARY KEY REFERENCES entries(id) ON DELETE CASCADE,
  file_path        TEXT NOT NULL,
  duration_seconds REAL
);