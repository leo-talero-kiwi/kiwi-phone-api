"""Custom exceptions and FastAPI exception handlers for kiwi-phone-api."""

# --------------------------------------------------------------------------------------
# Libraries
# --------------------------------------------------------------------------------------
from fastapi import Request
from fastapi.responses import JSONResponse

# --------------------------------------------------------------------------------------
# Exceptions
# --------------------------------------------------------------------------------------


class PhoneNormalizationError(Exception):
    """Raised when a raw phone string cannot be normalized to E.164 format.

    Args:
        message: Human-readable description of the validation failure.
        code: Machine-readable error code returned to API consumers.
    """

    def __init__(self, message: str, code: str = "INVALID_PHONE") -> None:
        super().__init__(message)
        self.message = message
        self.code = code


# --------------------------------------------------------------------------------------
# Functions
# --------------------------------------------------------------------------------------


async def phone_normalization_error_handler(
    request: Request,
    exc: PhoneNormalizationError,
) -> JSONResponse:
    """Translate a PhoneNormalizationError into a 422 HTTP response.

    Registered as a FastAPI exception handler in main.py. Converts the
    domain-level validation error into a structured JSON body so callers
    receive a consistent error envelope regardless of which endpoint raised.

    Args:
        request: The incoming FastAPI request (unused but required by the
            FastAPI exception handler protocol).
        exc: The PhoneNormalizationError instance that was raised.

    Returns:
        A JSONResponse with HTTP 422 and a body containing ``detail`` and
        ``code`` fields.
    """
    return JSONResponse(
        status_code=422,
        content={"detail": exc.message, "code": exc.code},
    )
