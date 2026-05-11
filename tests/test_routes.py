import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", str(tmp_path / "test.db"))
    from src.main import app
    with TestClient(app) as c:
        yield c


# ── /health ──────────────────────────────────────────────────────────────────

def test_health(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


# ── /normalize ───────────────────────────────────────────────────────────────

def test_normalize_10_digit(client: TestClient) -> None:
    response = client.post("/normalize", json={"phone": "7873204362"})
    assert response.status_code == 200
    assert response.json() == {"normalized": "+17873204362"}


def test_normalize_already_e164(client: TestClient) -> None:
    response = client.post("/normalize", json={"phone": "+17873204362"})
    assert response.status_code == 200
    assert response.json() == {"normalized": "+17873204362"}


def test_normalize_with_explicit_country_code(client: TestClient) -> None:
    response = client.post("/normalize", json={"phone": "5551234567", "country_code": "52"})
    assert response.status_code == 200
    assert response.json() == {"normalized": "+525551234567"}


def test_normalize_invalid_returns_422(client: TestClient) -> None:
    response = client.post("/normalize", json={"phone": "123"})
    assert response.status_code == 422
    body = response.json()
    assert "detail" in body
    assert "raw" in body
    assert body["raw"] == "123"
    assert "reason" in body
    assert body["reason"]  # non-empty string


# ── /batch-normalize ─────────────────────────────────────────────────────────

def test_batch_normalize_all_success(client: TestClient) -> None:
    response = client.post(
        "/batch-normalize",
        json={"phones": ["7873204362", "17873204362"]},
    )
    assert response.status_code == 200
    results = response.json()["results"]
    assert len(results) == 2
    assert all(r["error"] is None for r in results)
    assert results[0]["normalized"] == "+17873204362"
    assert results[1]["normalized"] == "+17873204362"


def test_batch_normalize_partial_success(client: TestClient) -> None:
    response = client.post(
        "/batch-normalize",
        json={"phones": ["7873204362", "123"]},
    )
    assert response.status_code == 200
    results = response.json()["results"]
    assert results[0]["normalized"] == "+17873204362"
    assert results[0]["error"] is None
    assert results[1]["normalized"] is None
    assert results[1]["error"] is not None
    assert results[1]["raw"] == "123"


def test_batch_normalize_all_invalid(client: TestClient) -> None:
    response = client.post(
        "/batch-normalize",
        json={"phones": ["123", "456"]},
    )
    assert response.status_code == 200
    results = response.json()["results"]
    assert all(r["normalized"] is None for r in results)
    assert all(r["error"] is not None for r in results)


def test_batch_normalize_with_country_code(client: TestClient) -> None:
    response = client.post(
        "/batch-normalize",
        json={"phones": ["5551234567"], "country_code": "52"},
    )
    assert response.status_code == 200
    assert response.json()["results"][0]["normalized"] == "+525551234567"


def test_batch_normalize_empty_list(client: TestClient) -> None:
    response = client.post("/batch-normalize", json={"phones": []})
    assert response.status_code == 200
    assert response.json() == {"results": []}


def test_normalize_invalid_country_code_returns_422(client: TestClient) -> None:
    response = client.post("/normalize", json={"phone": "7873204362", "country_code": "abc"})
    assert response.status_code == 422
