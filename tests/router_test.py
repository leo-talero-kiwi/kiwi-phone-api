"""Integration tests for the phone normalization HTTP endpoints."""

# --------------------------------------------------------------------------------------
# Libraries
# --------------------------------------------------------------------------------------
import pytest
from fastapi.testclient import TestClient

# --------------------------------------------------------------------------------------
# Functions
# - Note1: All tests receive an isolated tmp_db via the client fixture in conftest.py,
# -        so SQLite writes do not affect other tests or the development database.
# --------------------------------------------------------------------------------------


class TestHealthEndpoint:
    """Tests for GET /health."""

    def test_health_returns_200(self, client: TestClient) -> None:
        """GET /health responds with HTTP 200."""
        response = client.get("/health")
        assert response.status_code == 200

    def test_health_body_contains_status_ok(self, client: TestClient) -> None:
        """GET /health response body contains {"status": "ok"}."""
        response = client.get("/health")
        assert response.json() == {"status": "ok"}


class TestNormalizeEndpoint:
    """Tests for POST /normalize."""

    def test_normalize_valid_ten_digit_returns_200(self, client: TestClient) -> None:
        """Valid 10-digit NANP number returns 200 with E.164 result."""
        response = client.post("/normalize", json={"phone": "7873204362"})
        assert response.status_code == 200
        assert response.json() == {"normalized": "+17873204362"}

    def test_normalize_formatted_e164_returns_200(self, client: TestClient) -> None:
        """Formatted E.164 number is stripped and returned correctly."""
        response = client.post("/normalize", json={"phone": "+1 (787) 320-4362"})
        assert response.status_code == 200
        assert response.json()["normalized"] == "+17873204362"

    def test_normalize_too_short_returns_422(self, client: TestClient) -> None:
        """Input with fewer than 8 digits returns HTTP 422."""
        response = client.post("/normalize", json={"phone": "123"})
        assert response.status_code == 422
        body = response.json()
        assert "detail" in body
        assert body["code"] == "INVALID_PHONE"

    def test_normalize_empty_string_returns_422(self, client: TestClient) -> None:
        """Empty phone string returns HTTP 422."""
        response = client.post("/normalize", json={"phone": ""})
        assert response.status_code == 422

    def test_normalize_missing_field_returns_422(self, client: TestClient) -> None:
        """Missing 'phone' field returns HTTP 422 via Pydantic validation."""
        response = client.post("/normalize", json={})
        assert response.status_code == 422

    def test_normalize_eleven_digits_returns_e164(self, client: TestClient) -> None:
        """11-digit NANP number with country code returns correct E.164."""
        response = client.post("/normalize", json={"phone": "17873204362"})
        assert response.status_code == 200
        assert response.json()["normalized"] == "+17873204362"

    def test_normalize_double_zero_prefix_returns_e164(
        self, client: TestClient
    ) -> None:
        """International '00' prefix is converted to E.164 '+'."""
        response = client.post("/normalize", json={"phone": "0017873204362"})
        assert response.status_code == 200
        assert response.json()["normalized"] == "+17873204362"


class TestBatchNormalizeEndpoint:
    """Tests for POST /batch-normalize."""

    def test_batch_empty_list_returns_200_empty_array(self, client: TestClient) -> None:
        """Empty phones list returns HTTP 200 with an empty array."""
        response = client.post("/batch-normalize", json={"phones": []})
        assert response.status_code == 200
        assert response.json() == []

    def test_batch_all_valid_returns_all_success(self, client: TestClient) -> None:
        """All valid phone numbers in the batch return success items."""
        response = client.post(
            "/batch-normalize",
            json={"phones": ["7873204362", "17873204362"]},
        )
        assert response.status_code == 200
        items = response.json()
        assert len(items) == 2
        assert all(item["success"] for item in items)

    def test_batch_mixed_valid_and_invalid_per_item_results(
        self, client: TestClient
    ) -> None:
        """Mixed batch returns per-item results without failing the request."""
        response = client.post(
            "/batch-normalize",
            json={"phones": ["7873204362", "123"]},
        )
        assert response.status_code == 200
        items = response.json()
        assert len(items) == 2

        valid_item = items[0]
        assert valid_item["success"] is True
        assert valid_item["normalized"] == "+17873204362"
        assert valid_item["error"] is None

        invalid_item = items[1]
        assert invalid_item["success"] is False
        assert invalid_item["normalized"] is None
        assert invalid_item["error"] is not None

    def test_batch_null_item_returns_failure_for_that_item(
        self, client: TestClient
    ) -> None:
        """Null item in the list is reported as a per-item failure."""
        response = client.post(
            "/batch-normalize",
            json={"phones": [None, "7873204362"]},
        )
        assert response.status_code == 200
        items = response.json()
        assert len(items) == 2

        null_item = items[0]
        assert null_item["success"] is False
        assert null_item["input"] is None
        assert null_item["error"] is not None

        valid_item = items[1]
        assert valid_item["success"] is True

    def test_batch_preserves_input_order(self, client: TestClient) -> None:
        """Response items are in the same order as the request phones list."""
        phones = ["7873204362", "123", "17873204362"]
        response = client.post("/batch-normalize", json={"phones": phones})
        assert response.status_code == 200
        items = response.json()
        for i, (item, phone) in enumerate(zip(items, phones)):
            assert item["input"] == phone, f"Order mismatch at index {i}"

    @pytest.mark.parametrize(
        "phone",
        ["+17873204362", "+1 (787) 320-4362", "7873204362", "17873204362"],
    )
    def test_batch_single_valid_number_parametrized(
        self, client: TestClient, phone: str
    ) -> None:
        """Each spec-defined normalization case succeeds inside a batch."""
        response = client.post("/batch-normalize", json={"phones": [phone]})
        assert response.status_code == 200
        item = response.json()[0]
        assert item["success"] is True
        assert item["normalized"].startswith("+1")
