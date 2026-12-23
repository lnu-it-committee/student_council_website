from typing import Annotated

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
)
from pydantic_core import PydanticCustomError

from schemas.common import (
    PG_INT32_MAX,
    blank_to_none,
    reject_null_bytes,
    validate_optional_http_url,
)

ShortText = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=255),
    AfterValidator(reject_null_bytes),
]
GroupText = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=50),
    AfterValidator(reject_null_bytes),
]
LongText = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=5000),
    AfterValidator(reject_null_bytes),
]


class MemberCreate(BaseModel):
    name: ShortText
    group: GroupText
    role: ShortText
    committee: str | None = Field(default=None, max_length=255)
    bio: LongText
    photo_url: str | None = Field(default=None, max_length=2048)
    telegram_url: str | None = Field(default=None, max_length=2048)
    display_order: int = Field(default=0, ge=0, le=PG_INT32_MAX)

    @field_validator("committee", mode="before")
    @classmethod
    def normalize_committee(cls, value: str | None) -> str | None:
        return reject_null_bytes(blank_to_none(value))

    @field_validator("photo_url", "telegram_url", mode="before")
    @classmethod
    def normalize_urls(cls, value: str | None) -> str | None:
        return validate_optional_http_url(value)


class MemberUpdate(BaseModel):
    name: ShortText | None = None
    group: GroupText | None = None
    role: ShortText | None = None
    committee: str | None = Field(default=None, max_length=255)
    bio: LongText | None = None
    photo_url: str | None = Field(default=None, max_length=2048)
    telegram_url: str | None = Field(default=None, max_length=2048)
    display_order: int | None = Field(default=None, ge=0, le=PG_INT32_MAX)

    @field_validator("name", "group", "role", "bio", "display_order", mode="before")
    @classmethod
    def forbid_null(cls, value: object) -> object:
        if value is None:
            raise PydanticCustomError("null_forbidden", "Поле не може бути null")
        return value

    @field_validator("committee", mode="before")
    @classmethod
    def normalize_committee(cls, value: str | None) -> str | None:
        return reject_null_bytes(blank_to_none(value))

    @field_validator("photo_url", "telegram_url", mode="before")
    @classmethod
    def normalize_urls(cls, value: str | None) -> str | None:
        return validate_optional_http_url(value)


class MemberResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    group: str
    role: str
    committee: str | None
    bio: str
    photo_url: str | None
    telegram_url: str | None
    display_order: int
