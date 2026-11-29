import os
import sqlite3

from scoring import score_lead


def get_connection(path):
    """Open the SQLite file. Row factory lets us read columns by name."""
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(conn):
    """Create the leads table from schema.sql (safe to run many times)."""
    schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
    with open(schema_path, encoding="utf-8") as f:
        conn.executescript(f.read())
    conn.commit()


def insert_lead(conn, data):
    """Score a VALID lead on the server and save it. Returns the new id.
    Every value goes in through a ? placeholder, never glued into the SQL."""
    score, label = score_lead(data)
    cursor = conn.execute(
        "INSERT INTO leads (name, business, platform, city, post_text, contact, score, label) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (
            data["name"].strip(),
            (data.get("business") or "").strip(),
            data["platform"],
            (data.get("city") or "").strip(),
            data["post_text"].strip(),
            (data.get("contact") or "").strip(),
            score,
            label,
        ),
    )
    conn.commit()
    return cursor.lastrowid
