-- One table for all leads.
-- Running this file twice is safe because of IF NOT EXISTS.
CREATE TABLE IF NOT EXISTS leads (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    name       TEXT NOT NULL,
    business   TEXT NOT NULL DEFAULT '',
    platform   TEXT NOT NULL CHECK (platform IN ('linkedin', 'instagram', 'facebook')),
    city       TEXT NOT NULL DEFAULT '',
    post_text  TEXT NOT NULL,
    contact    TEXT NOT NULL DEFAULT '',
    score      INTEGER NOT NULL,
    label      TEXT NOT NULL CHECK (label IN ('hot', 'warm', 'cold')),
    status     TEXT NOT NULL DEFAULT 'new' CHECK (status IN ('new', 'contacted', 'won', 'lost')),
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
