"""SQLite persistence layer for normalization attempt logging."""

# --------------------------------------------------------------------------------------
# Libraries
# --------------------------------------------------------------------------------------
import logging
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

# --------------------------------------------------------------------------------------
# Global Variables
# - Note1: DB_PATH is a module-level name so tests can patch it via monkeypatch.
# --------------------------------------------------------------------------------------
DB_PATH: Path = Path("data") / "normalization_log.db"

_CREATE_TABLE_SQL: str = """
    CREATE TABLE IF NOT EXISTS normalization_log (
        id                INTEGER PRIMARY KEY AUTOINCREMENT,
        raw_input         TEXT,
        normalized_result TEXT,
        success           INTEGER NOT NULL,
        error_message     TEXT,
        created_at        TEXT    NOT NULL
    )
"""

_logger = logging.getLogger(__name__)

# --------------------------------------------------------------------------------------
# Functions
# --------------------------------------------------------------------------------------


def init_db() -> None:
    """Initialize the SQLite database and create the normalization log table.

    Creates the data directory if it does not exist, then issues a
    CREATE TABLE IF NOT EXISTS statement so repeated calls are idempotent.
    Intended to be called once during application startup via the FastAPI
    lifespan context manager.

    Raises:
        sqlite3.Error: If the database file cannot be created or the schema
            statement fails.
    """
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(_CREATE_TABLE_SQL)
        conn.commit()


def log_attempt(
    raw: str | None,
    result: str | None,
    success: bool,
    error: str | None,
) -> None:
    """Log a phone normalization attempt to SQLite on a best-effort basis.

    Inserts one row into normalization_log. If the write fails for any
    reason — disk full, permissions, or schema mismatch — the error is
    logged to stderr and the function returns normally. The caller's HTTP
    response is never blocked by a logging failure.

    Args:
        raw: The raw phone string received from the caller, or None for
            null batch items.
        result: The normalized E.164 string on success, or None on failure.
        success: True if normalization succeeded, False otherwise.
        error: Human-readable error message on failure, or None on success.
    """
    _INSERT_SQL = """
        INSERT INTO normalization_log
            (raw_input, normalized_result, success, error_message, created_at)
        VALUES (?, ?, ?, ?, ?)
    """
    try:
        with sqlite3.connect(DB_PATH) as conn:
            conn.execute(
                _INSERT_SQL,
                (
                    raw,
                    result,
                    1 if success else 0,
                    error,
                    datetime.now(timezone.utc).isoformat(),
                ),
            )
            conn.commit()
    except Exception:  # noqa: BLE001
        # Best-effort: never propagate DB failures to the HTTP response.
        _logger.error(
            "Failed to log normalization attempt for input='%s'",
            raw,
            exc_info=True,
        )
