"""Pydantic-схеми для автентифікації та моделі адміністратора (``User``)."""

import re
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

from schemas.common import blank_to_none, reject_null_bytes

NonEmptyPassword = Annotated[
    str,
    StringConstraints(min_length=1),
    AfterValidator(reject_null_bytes),
]

ADMIN_PASSWORD_MIN_LENGTH = 8
BCRYPT_MAX_PASSWORD_BYTES = 72
EMAIL_MAX_LENGTH = 254
EMAIL_LOCAL_MAX_LENGTH = 64
_EMAIL_LOCAL_RE = re.compile(r"[a-z0-9!#$%&'*+/=?^_`{|}~-]+(?:\.[a-z0-9!#$%&'*+/=?^_`{|}~-]+)*")
_EMAIL_DOMAIN_LABEL_RE = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?")


def is_valid_email(email: str) -> bool:
    if len(email) > EMAIL_MAX_LENGTH or email.count("@") != 1:
        return False
    local, domain = email.split("@")
    if len(local) > EMAIL_LOCAL_MAX_LENGTH or not _EMAIL_LOCAL_RE.fullmatch(local):
        return False
    labels = domain.split(".")
    return len(labels) >= 2 and all(_EMAIL_DOMAIN_LABEL_RE.fullmatch(label) for label in labels)


class LoginRequest(BaseModel):
    email: str
    password: NonEmptyPassword

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        if isinstance(value, str):
            reject_null_bytes(value)
            stripped = value.strip().lower()
            if not stripped:
                raise PydanticCustomError("email_blank", "Email не може бути порожнім")
            return stripped
        return value


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    full_name: str | None
    role: str | None
    is_active: bool


class AdminCreate(BaseModel):
    email: str
    password: str
    full_name: str | None = Field(default=None, max_length=255)
    role: str | None = Field(default=None, max_length=100)

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        if not isinstance(value, str):
            raise PydanticCustomError("email_type", "Email має бути рядком")
        email = value.strip().lower()
        if not is_valid_email(email):
            raise PydanticCustomError("email_format", "Некоректний email")
        return email

    @field_validator("password")
    @classmethod
    def check_password_length(cls, value: str) -> str:
        reject_null_bytes(value)
        if not value.strip():
            raise PydanticCustomError("password_blank", "Пароль не може складатися лише з пробілів")
        if len(value) < ADMIN_PASSWORD_MIN_LENGTH:
            raise PydanticCustomError(
                "password_too_short",
                "Пароль має містити щонайменше {min_length} символів",
                {"min_length": ADMIN_PASSWORD_MIN_LENGTH},
            )
        if len(value.encode("utf-8")) > BCRYPT_MAX_PASSWORD_BYTES:
            raise PydanticCustomError(
                "password_too_long",
                "Пароль задовгий (максимум {max_bytes} байти)",
                {"max_bytes": BCRYPT_MAX_PASSWORD_BYTES},
            )
        return value

    @field_validator("full_name", "role", mode="before")
    @classmethod
    def empty_to_none(cls, value: str | None) -> str | None:
        return reject_null_bytes(blank_to_none(value))
