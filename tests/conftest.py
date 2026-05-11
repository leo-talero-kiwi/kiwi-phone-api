"""Shared pytest fixtures for the kiwi-phone-api test suite."""

# --------------------------------------------------------------------------------------
# Libraries
# --------------------------------------------------------------------------------------
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from kiwi_phone_api.main import app

# --------------------------------------------------------------------------------------
# Functions
# - Note1: tmp_db must be declared before client so DB_PATH is patched before
# -        the TestClient triggers the lifespan (which calls init_db).
# --------------------------------------------------------------------------------------


@pytest.fixture
def tmp_db(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Patch DB_PATH to an isolated temp file for each test.

    Redirects all SQLite operations to a temporary directory so tests do
    not interfere with each other or with the development database.

    Args:
        tmp_path: pytest built-in fixture providing a per-test temp directory.
        monkeypatch: pytest built-in fixture for reversible attribute patching.

    Returns:
        The Path pointing to the temporary SQLite database file.
    """
    db_file = tmp_path / "test_normalization.db"
    monkeypatch.setattr("kiwi_phone_api.db.DB_PATH", db_file)
    return db_file


@pytest.fixture
def client(tmp_db: Path):
    """Provide a FastAPI TestClient with an isolated temporary database.

    Depends on tmp_db to ensure DB_PATH is patched before the TestClient
    context manager triggers the app lifespan (and thus init_db).

    Args:
        tmp_db: The tmp_db fixture — declared as a dependency to guarantee
            DB_PATH is patched before lifespan starts.

    Yields:
        A configured TestClient wrapping the kiwi-phone-api FastAPI app.
    """
    with TestClient(app) as test_client:
        yield test_client
