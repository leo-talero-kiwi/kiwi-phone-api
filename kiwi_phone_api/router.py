"""FastAPI router defining the phone normalization HTTP endpoints."""

# --------------------------------------------------------------------------------------
# Libraries
# --------------------------------------------------------------------------------------
from fastapi import APIRouter
from starlette.status import (
    HTTP_200_OK,
    HTTP_422_UNPROCESSABLE_ENTITY,
)

from kiwi_phone_api.db import log_attempt
from kiwi_phone_api.exceptions import PhoneNormalizationError
from kiwi_phone_api.normalizer import normalize
from kiwi_phone_api.schemas import (
    BatchNormalizeItem,
    BatchNormalizeRequest,
    HealthResponse,
    NormalizeRequest,
    NormalizeResponse,
)

# --------------------------------------------------------------------------------------
# Global Variables
# --------------------------------------------------------------------------------------
router = APIRouter()

# --------------------------------------------------------------------------------------
# Functions
# --------------------------------------------------------------------------------------


@router.get(
    "/health",
    name="Health Check",
    status_code=HTTP_200_OK,
    response_model=HealthResponse,
    responses={
        HTTP_200_OK: {
            "description": "Service is running and reachable.",
            "content": {
                "application/json": {"example": {"status": "ok"}},
            },
        },
    },
)
async def health() -> HealthResponse:
    """Return the service liveness status.

    Returns:
        A HealthResponse with status "ok" whenever the service is reachable.
    """
    return HealthResponse(status="ok")


@router.post(
    "/normalize",
    name="Normalize Phone Number",
    status_code=HTTP_200_OK,
    response_model=NormalizeResponse,
    responses={
        HTTP_200_OK: {
            "description": "Phone number successfully normalized to E.164.",
            "content": {
                "application/json": {
                    "example": {"normalized": "+17873204362"},
                },
            },
        },
        HTTP_422_UNPROCESSABLE_ENTITY: {
            "description": "Input cannot be normalized to a valid NANP number.",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Phone number too short: '123'.",
                        "code": "INVALID_PHONE",
                    },
                },
            },
        },
    },
)
async def normalize_phone(body: NormalizeRequest) -> NormalizeResponse:
    """Normalize a single raw phone string to E.164 format.

    Attempts to normalize the submitted phone number using the NANP
    rule set. Logs every attempt to SQLite regardless of outcome.

    Args:
        body: Request body containing the raw phone string to normalize.

    Returns:
        A NormalizeResponse with the E.164-formatted number on success.

    Raises:
        PhoneNormalizationError: Propagated as a 422 response via the
            registered FastAPI exception handler when the input cannot
            be normalized.
    """
    try:
        result = normalize(body.phone)
    except PhoneNormalizationError as exc:
        log_attempt(body.phone, None, False, exc.message)
        raise
    else:
        log_attempt(body.phone, result, True, None)
        return NormalizeResponse(normalized=result)


@router.post(
    "/batch-normalize",
    name="Batch Normalize Phone Numbers",
    status_code=HTTP_200_OK,
    response_model=list[BatchNormalizeItem],
    responses={
        HTTP_200_OK: {
            "description": (
                "Per-item results. Each item reports success or failure "
                "independently; a single invalid phone does not fail the batch."
            ),
            "content": {
                "application/json": {
                    "example": [
                        {
                            "input": "7873204362",
                            "normalized": "+17873204362",
                            "success": True,
                            "error": None,
                        },
                        {
                            "input": "123",
                            "normalized": None,
                            "success": False,
                            "error": "Phone number too short: '123'.",
                        },
                    ],
                },
            },
        },
    },
)
async def batch_normalize(body: BatchNormalizeRequest) -> list[BatchNormalizeItem]:
    """Normalize a list of raw phone strings to E.164 format.

    Processes each phone number independently. Null items and invalid
    numbers are reported as failures without blocking the rest of the
    batch. Every attempt is logged to SQLite on a best-effort basis.

    Args:
        body: Request body containing the list of raw phone strings.
            Null list items are accepted and reported as individual errors.

    Returns:
        A list of BatchNormalizeItem with one entry per input phone,
        preserving the original order.
    """
    items: list[BatchNormalizeItem] = []

    for phone in body.phones:
        if phone is None:
            _null_error = "Phone number cannot be None."
            log_attempt(None, None, False, _null_error)
            items.append(
                BatchNormalizeItem(
                    input=None,
                    normalized=None,
                    success=False,
                    error=_null_error,
                )
            )
            continue

        try:
            result = normalize(phone)
        except PhoneNormalizationError as exc:
            log_attempt(phone, None, False, exc.message)
            items.append(
                BatchNormalizeItem(
                    input=phone,
                    normalized=None,
                    success=False,
                    error=exc.message,
                )
            )
        else:
            log_attempt(phone, result, True, None)
            items.append(
                BatchNormalizeItem(
                    input=phone,
                    normalized=result,
                    success=True,
                    error=None,
                )
            )

    return items
