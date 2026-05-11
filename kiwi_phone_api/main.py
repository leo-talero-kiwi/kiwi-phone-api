"""FastAPI application factory and lifespan for kiwi-phone-api."""

# --------------------------------------------------------------------------------------
# Libraries
# --------------------------------------------------------------------------------------
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from kiwi_phone_api.db import init_db
from kiwi_phone_api.exceptions import (
    PhoneNormalizationError,
    phone_normalization_error_handler,
)
from kiwi_phone_api.router import router

# --------------------------------------------------------------------------------------
# Functions
# --------------------------------------------------------------------------------------


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Manage application startup and shutdown lifecycle.

    Initializes the SQLite database schema on startup so the
    normalization_log table is always present before the first request.

    Args:
        app: The FastAPI application instance (unused; required by the
            lifespan protocol).

    Yields:
        Control to the application after startup tasks complete.
    """
    init_db()
    yield


app = FastAPI(
    title="kiwi-phone-api",
    description="E.164 phone number normalization microservice for NANP numbers.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_exception_handler(PhoneNormalizationError, phone_normalization_error_handler)  # type: ignore[arg-type]
app.include_router(router)
