from pydantic import BaseModel, Field


class NormalizeRequest(BaseModel):
    phone: str
    country_code: str = Field(default="1", pattern=r"^\d{1,3}$")


class NormalizeResponse(BaseModel):
    normalized: str


class BatchNormalizeRequest(BaseModel):
    phones: list[str]
    country_code: str = Field(default="1", pattern=r"^\d{1,3}$")


class BatchNormalizeItem(BaseModel):
    raw: str
    normalized: str | None
    error: str | None


class BatchNormalizeResponse(BaseModel):
    results: list[BatchNormalizeItem]
