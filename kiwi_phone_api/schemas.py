"""Pydantic request and response schemas for the phone normalization API."""

# --------------------------------------------------------------------------------------
# Libraries
# --------------------------------------------------------------------------------------
from pydantic import BaseModel

# --------------------------------------------------------------------------------------
# Classes
# --------------------------------------------------------------------------------------


class NormalizeRequest(BaseModel):
    """Request body for POST /normalize.

    Attributes:
        phone: The raw phone string to normalize. May contain formatting
            characters such as spaces, dashes, parentheses, and dots.
    """

    phone: str


class NormalizeResponse(BaseModel):
    """Response body for POST /normalize.

    Attributes:
        normalized: The E.164-formatted phone number, e.g. "+17873204362".
    """

    normalized: str


class BatchNormalizeRequest(BaseModel):
    """Request body for POST /batch-normalize.

    Attributes:
        phones: List of raw phone strings to normalize. Null items are
            processed individually and reported as failures rather than
            rejecting the entire request.
    """

    phones: list[str | None]


class BatchNormalizeItem(BaseModel):
    """Per-item result in a batch normalization response.

    Attributes:
        input: The original raw phone string submitted by the caller, or
            None for null list items.
        normalized: The E.164 result on success, or None on failure.
        success: True if normalization succeeded, False otherwise.
        error: Human-readable failure reason on error, or None on success.
    """

    input: str | None
    normalized: str | None
    success: bool
    error: str | None = None


class HealthResponse(BaseModel):
    """Response body for GET /health.

    Attributes:
        status: Service health status string. Always "ok" when reachable.
    """

    status: str
