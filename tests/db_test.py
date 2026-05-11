"""Unit tests for the SQLite persistence layer."""

# --------------------------------------------------------------------------------------
# Libraries
# --------------------------------------------------------------------------------------
import sqlite3
from pathlib import Path

import pytest

from kiwi_phone_api.db import init_db, log_attempt

# --------------------------------------------------------------------------------------
# Functions
# - Note1: Every test uses the tmp_db fixture to redirect DB_PATH to a temp file.
# - Note2: Direct sqlite3 queries verify the schema and row content independently
# -        of the production code paths.
# --------------------------------------------------------------------------------------


class TestInitDb:
    """Tests for init_db()."""

    def test_init_db_creates_normalization_log_table(self, tmp_db: Path) -> None:
        """init_db creates the normalization_log table if it does not exist."""
        init_db()
        with sqlite3.connect(tmp_db) as conn:
            cursor = conn.execute(
                "SELECT name FROM sqlite_master "
                "WHERE type='table' AND name='normalization_log'"
            )
            assert cursor.fetchone() is not None

    def test_init_db_is_idempotent(self, tmp_db: Path) -> None:
        """Calling init_db twice does not raise or corrupt the schema."""
        init_db()
        init_db()  # second call must be a no-op
        with sqlite3.connect(tmp_db) as conn:
            cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
            assert tables.count("normalization_log") == 1

    def test_init_db_creates_data_directory(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """init_db creates the parent data directory when it does not exist."""
        nested_db = tmp_path / "nested" / "dir" / "norm.db"
        monkeypatch.setattr("kiwi_phone_api.db.DB_PATH", nested_db)
        init_db()
        assert nested_db.exists()


class TestLogAttempt:
    """Tests for log_attempt()."""

    def test_log_attempt_success_row_persisted(self, tmp_db: Path) -> None:
        """A successful normalization attempt is written to the database."""
        init_db()
        log_attempt("+17873204362", "+17873204362", True, None)

        with sqlite3.connect(tmp_db) as conn:
            cursor = conn.execute(
                "SELECT raw_input, normalized_result, success, error_message "
                "FROM normalization_log"
            )
            row = cursor.fetchone()

        assert row is not None
        assert row[0] == "+17873204362"
        assert row[1] == "+17873204362"
        assert row[2] == 1  # success=True stored as integer 1
        assert row[3] is None

    def test_log_attempt_failure_row_persisted(self, tmp_db: Path) -> None:
        """A failed normalization attempt is written with success=0 and error set."""
        init_db()
        log_attempt("123", None, False, "Phone number too short.")

        with sqlite3.connect(tmp_db) as conn:
            cursor = conn.execute(
                "SELECT raw_input, normalized_result, success, error_message "
                "FROM normalization_log"
            )
            row = cursor.fetchone()

        assert row is not None
        assert row[0] == "123"
        assert row[1] is None
        assert row[2] == 0  # success=False stored as integer 0
        assert row[3] == "Phone number too short."

    def test_log_attempt_null_input_stored_as_none(self, tmp_db: Path) -> None:
        """Null batch items are stored with raw_input=NULL in the database."""
        init_db()
        log_attempt(None, None, False, "Phone number cannot be None.")

        with sqlite3.connect(tmp_db) as conn:
            cursor = conn.execute("SELECT raw_input FROM normalization_log")
            row = cursor.fetchone()

        assert row[0] is None

    def test_log_attempt_created_at_is_populated(self, tmp_db: Path) -> None:
        """Every logged row has a non-empty created_at timestamp."""
        init_db()
        log_attempt("7873204362", "+17873204362", True, None)

        with sqlite3.connect(tmp_db) as conn:
            cursor = conn.execute("SELECT created_at FROM normalization_log")
            row = cursor.fetchone()

        assert row[0] is not None
        assert "T" in row[0]  # ISO-8601 format contains 'T' separator

    def test_log_attempt_db_failure_does_not_raise(
        self, tmp_db: Path, mocker: pytest.MonkeyPatch
    ) -> None:
        """A SQLite write failure is swallowed — the function never raises."""
        mocker.patch(
            "kiwi_phone_api.db.sqlite3.connect",
            side_effect=sqlite3.OperationalError("disk full"),
        )
        # Must complete without raising any exception.
        result = log_attempt("7873204362", None, False, "test error")
        assert result is None
