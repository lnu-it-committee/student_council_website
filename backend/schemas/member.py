from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator

ShortText = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=255),
]
GroupText = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=50),
]
LongText = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1),
]


def _blank_to_none(value: str | None) -> str | None:
    if isinstance(value, str):
        stripped = value.strip()
        return stripped or None
    return value


class MemberCreate(BaseModel):
    """Схема для додавання учасника Студради з адмін-панелі."""

    name: ShortText
    group: GroupText
    role: ShortText
    committee: str | None = Field(default=None, max_length=255)
    bio: LongText
    photo_url: str | None = Field(default=None, max_length=2048)
    telegram_url: str | None = Field(default=None, max_length=2048)
    display_order: int = Field(default=0, ge=0)

    @field_validator("committee", "photo_url", "telegram_url", mode="before")
    @classmethod
    def normalize_optional(cls, value: str | None) -> str | None:
        """Перетворює порожній рядок на ``None``."""
        return _blank_to_none(value)


class MemberUpdate(BaseModel):
    """Схема для часткового оновлення учасника (``PATCH``)."""

    name: ShortText | None = None
    group: GroupText | None = None
    role: ShortText | None = None
    committee: str | None = Field(default=None, max_length=255)
    bio: LongText | None = None
    photo_url: str | None = Field(default=None, max_length=2048)
    telegram_url: str | None = Field(default=None, max_length=2048)
    display_order: int | None = Field(default=None, ge=0)

    @field_validator("name", "group", "role", "bio", "display_order", mode="before")
    @classmethod
    def forbid_null(cls, value: object) -> object:
        """Забороняє ``null`` для обов'язкових полів."""
        if value is None:
            raise ValueError("Поле не може бути null")
        return value

    @field_validator("committee", "photo_url", "telegram_url", mode="before")
    @classmethod
    def normalize_optional(cls, value: str | None) -> str | None:
        """Перетворює порожній рядок на ``None``."""
        return _blank_to_none(value)


class MemberResponse(BaseModel):
    """Схема відповіді з даними учасника Студради."""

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

