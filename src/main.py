from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from src.db import init_db
from src.exceptions import InvalidPhoneError
from src.routes import router


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    init_db()
    yield


app = FastAPI(title="kiwi-phone-api", lifespan=lifespan)


@app.exception_handler(InvalidPhoneError)
async def invalid_phone_handler(request: Request, exc: InvalidPhoneError) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={"detail": str(exc), "raw": exc.raw, "reason": exc.reason},
    )


app.include_router(router)
