import sqlite3

import pytest

from src.db import init_db, log_attempt


@pytest.fixture
def db_path(tmp_path, monkeypatch):
    path = str(tmp_path / "test.db")
    monkeypatch.setenv("DATABASE_URL", path)
    return path


def test_init_db_creates_table(db_path: str) -> None:
    init_db()
    with sqlite3.connect(db_path) as conn:
        cursor = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='normalization_log'"
        )
        assert cursor.fetchone() is not None


def test_init_db_is_idempotent(db_path: str) -> None:
    init_db()
    init_db()  # second call must not raise
    with sqlite3.connect(db_path) as conn:
        count = conn.execute("SELECT COUNT(*) FROM normalization_log").fetchone()[0]
    assert count == 0


def test_log_attempt_success(db_path: str) -> None:
    init_db()
    log_attempt("+17873204362", "+17873204362", success=True)
    with sqlite3.connect(db_path) as conn:
        row = conn.execute(
            "SELECT raw_phone, result, success FROM normalization_log"
        ).fetchone()
    assert row == ("+17873204362", "+17873204362", 1)


def test_log_attempt_failure(db_path: str) -> None:
    init_db()
    log_attempt("123", None, success=False)
    with sqlite3.connect(db_path) as conn:
        row = conn.execute(
            "SELECT raw_phone, result, success FROM normalization_log"
        ).fetchone()
    assert row == ("123", None, 0)


def test_log_attempt_timestamp_is_iso8601(db_path: str) -> None:
    from datetime import datetime
    init_db()
    log_attempt("7873204362", "+17873204362", success=True)
    with sqlite3.connect(db_path) as conn:
        ts = conn.execute("SELECT timestamp FROM normalization_log").fetchone()[0]
    # Must parse without error as ISO 8601
    datetime.fromisoformat(ts)
