from pydantic import BaseModel


class NormalizeRequest(BaseModel):
    phone: str
    country_code: str = "1"


class NormalizeResponse(BaseModel):
    normalized: str


class BatchNormalizeRequest(BaseModel):
    phones: list[str]
    country_code: str = "1"


class BatchNormalizeItem(BaseModel):
    raw: str
    normalized: str | None
    error: str | None


class BatchNormalizeResponse(BaseModel):
    results: list[BatchNormalizeItem]
