import os
import sqlite3
from datetime import datetime, timezone


def _get_db_path() -> str:
    return os.getenv("DATABASE_URL", "./phone_normalization.db")


def init_db() -> None:
    """Create the normalization_log table if it does not exist."""
    with sqlite3.connect(_get_db_path()) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS normalization_log (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                raw_phone TEXT    NOT NULL,
                result    TEXT,
                success   INTEGER NOT NULL,
                timestamp TEXT    NOT NULL
            )
            """
        )


def log_attempt(raw: str, result: str | None, success: bool) -> None:
    """Insert one row into normalization_log for each normalization attempt."""
    with sqlite3.connect(_get_db_path()) as conn:
        conn.execute(
            "INSERT INTO normalization_log (raw_phone, result, success, timestamp) VALUES (?, ?, ?, ?)",
            (raw, result, int(success), datetime.now(timezone.utc).isoformat()),
        )
