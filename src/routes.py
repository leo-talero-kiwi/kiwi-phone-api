from fastapi import APIRouter

from src.db import log_attempt
from src.exceptions import InvalidPhoneError
from src.models import (
    BatchNormalizeItem,
    BatchNormalizeRequest,
    BatchNormalizeResponse,
    NormalizeRequest,
    NormalizeResponse,
)
from src.normalizer import normalize

router = APIRouter()


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}


@router.post("/normalize", response_model=NormalizeResponse)
def normalize_phone(req: NormalizeRequest) -> NormalizeResponse:
    result = normalize(req.phone, req.country_code)
    log_attempt(req.phone, result, success=True)
    return NormalizeResponse(normalized=result)


@router.post("/batch-normalize", response_model=BatchNormalizeResponse)
def batch_normalize(req: BatchNormalizeRequest) -> BatchNormalizeResponse:
    results: list[BatchNormalizeItem] = []
    for phone in req.phones:
        try:
            normalized = normalize(phone, req.country_code)
            log_attempt(phone, normalized, success=True)
            results.append(BatchNormalizeItem(raw=phone, normalized=normalized, error=None))
        except InvalidPhoneError as exc:
            log_attempt(phone, None, success=False)
            results.append(BatchNormalizeItem(raw=phone, normalized=None, error=str(exc)))
    return BatchNormalizeResponse(results=results)
