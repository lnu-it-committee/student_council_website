from datetime import UTC, datetime
from typing import Annotated

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
)

from models.news import NewsSource
from schemas.common import reject_null_bytes, validate_optional_http_url

NonEmptyTitle = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=500),
    AfterValidator(reject_null_bytes),
]
NonEmptyContent = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=50000),
    AfterValidator(reject_null_bytes),
]


class NewsCreate(BaseModel):
    title: NonEmptyTitle
    content: NonEmptyContent
    image_url: str | None = Field(default=None, max_length=2048)
    event_date: datetime | None = None

    @field_validator("image_url", mode="before")
    @classmethod
    def normalize_image_url(cls, value: str | None) -> str | None:
        return validate_optional_http_url(value)

    @field_validator("event_date", mode="after")
    @classmethod
    def ensure_timezone_aware(cls, value: datetime | None) -> datetime | None:
        if value is not None and value.tzinfo is None:
            return value.replace(tzinfo=UTC)
        return value


class NewsResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    content: str
    image_url: str | None
    event_date: datetime | None
    published_at: datetime
    source: NewsSource
    source_url: str | None
