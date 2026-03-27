"""SQLite database module for storing clipboard items."""

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional


DB_PATH = Path.home() / ".config" / "clipboard-manager" / "clips.db"


def init_db() -> None:
    """Initialize the database and create tables if they don't exist."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS clips (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL,
            note TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_timestamp ON clips(timestamp DESC)
    """)

    conn.commit()
    conn.close()


def save_clip(content: str, note: Optional[str] = None) -> int:
    """Save a clipboard item to the database.

    Args:
        content: The clipboard content text
        note: Optional note/context for the clip

    Returns:
        The ID of the newly created clip
    """
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO clips (content, note, timestamp) VALUES (?, ?, ?)",
        (content, note, datetime.now().isoformat())
    )

    clip_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return clip_id


def get_recent_clips(limit: int = 10) -> list[tuple]:
    """Get the most recent clipboard items.

    Args:
        limit: Maximum number of clips to return

    Returns:
        List of tuples (id, content, note, timestamp)
    """
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, content, note, timestamp FROM clips ORDER BY timestamp DESC LIMIT ?",
        (limit,)
    )

    clips = cursor.fetchall()
    conn.close()

    return clips


def get_all_clips() -> list[tuple]:
    """Get all clipboard items.

    Returns:
        List of tuples (id, content, note, timestamp)
    """
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, content, note, timestamp FROM clips ORDER BY timestamp DESC"
    )

    clips = cursor.fetchall()
    conn.close()

    return clips


def search_clips(query: str) -> list[tuple]:
    """Search clipboard items by content or note.

    Args:
        query: Search query string

    Returns:
        List of tuples (id, content, note, timestamp) matching the query
    """
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()

    search_pattern = f"%{query}%"
    cursor.execute(
        """SELECT id, content, note, timestamp FROM clips
           WHERE content LIKE ? OR note LIKE ?
           ORDER BY timestamp DESC""",
        (search_pattern, search_pattern)
    )

    clips = cursor.fetchall()
    conn.close()

    return clips


def delete_clip(clip_id: int) -> None:
    """Delete a clipboard item.

    Args:
        clip_id: ID of the clip to delete
    """
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()

    cursor.execute("DELETE FROM clips WHERE id = ?", (clip_id,))

    conn.commit()
    conn.close()


def clear_all_clips() -> None:
    """Delete all clipboard items."""
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()

    cursor.execute("DELETE FROM clips")

    conn.commit()
    conn.close()


def get_clip_by_id(clip_id: int) -> Optional[tuple]:
    """Get a specific clipboard item by ID.

    Args:
        clip_id: ID of the clip to retrieve

    Returns:
        Tuple (id, content, note, timestamp) or None if not found
    """
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, content, note, timestamp FROM clips WHERE id = ?",
        (clip_id,)
    )

    clip = cursor.fetchone()
    conn.close()

    return clip
