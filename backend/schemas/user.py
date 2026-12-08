"""Pydantic-схеми для автентифікації та моделі адміністратора (``User``)."""

import re
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator

NonEmptyPassword = Annotated[str, StringConstraints(min_length=1)]

ADMIN_PASSWORD_MIN_LENGTH = 8
BCRYPT_MAX_PASSWORD_BYTES = 72
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class LoginRequest(BaseModel):
    """Тіло запиту для входу адміністратора (``POST /auth/login``)."""

    email: str
    password: NonEmptyPassword

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        """Обрізає пробіли та зводить ``email`` до нижнього регістру."""
        if isinstance(value, str):
            stripped = value.strip().lower()
            if not stripped:
                raise ValueError("Email не може бути порожнім")
            return stripped
        return value


class TokenResponse(BaseModel):
    """Відповідь ендпоінта входу з підписаним JWT access-токеном."""

    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    """Публічне представлення облікового запису адміністратора (без хешу пароля)."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    full_name: str | None
    role: str | None
    is_active: bool


class AdminCreate(BaseModel):
    """Тіло запиту для додавання нового адміністратора (``POST /admins``).

    Адмін-панель на фронтенді надсилає лише ``email`` і ``password``,
    тому ``full_name`` і ``role`` опціональні.

    Атрибути:
        email: Пошта для входу. Пробіли обрізаються, регістр зводиться
            до нижнього — так само, як у ``POST /auth/login``, щоб
            ``Admin@Lnu.edu.ua`` і ``admin@lnu.edu.ua`` вважались одним акаунтом.
        password: Пароль у відкритому вигляді (у базі зберігається лише
            ``bcrypt``-хеш). Мінімум 8 символів. Максимум 72 байти — це межа
            алгоритму ``bcrypt``: довший пароль ``bcrypt`` відхиляє з помилкою,
            тому краще одразу повернути зрозумілу ``422``, а не ``500``.
        full_name: Ім'я або посада, напр. «Голова пресцентру» (до 255 символів).
        role: Роль або комітет адміністратора (до 100 символів).
    """

    email: str
    password: str
    full_name: str | None = Field(default=None, max_length=255)
    role: str | None = Field(default=None, max_length=100)

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        """Обрізає пробіли, зводить ``email`` до нижнього регістру і перевіряє формат."""
        if not isinstance(value, str):
            raise ValueError("Email має бути рядком")
        email = value.strip().lower()
        if not _EMAIL_RE.fullmatch(email) or len(email) > 255:
            raise ValueError("Некоректний email")
        return email

    @field_validator("password")
    @classmethod
    def check_password_length(cls, value: str) -> str:
        """Перевіряє, що пароль не коротший за 8 символів і вміщується в ліміт ``bcrypt``."""
        if len(value) < ADMIN_PASSWORD_MIN_LENGTH:
            raise ValueError(f"Пароль має містити щонайменше {ADMIN_PASSWORD_MIN_LENGTH} символів")
        if len(value.encode("utf-8")) > BCRYPT_MAX_PASSWORD_BYTES:
            raise ValueError("Пароль задовгий (максимум 72 байти)")
        return value

    @field_validator("full_name", "role", mode="before")
    @classmethod
    def empty_to_none(cls, value: str | None) -> str | None:
        """Перетворює порожній рядок або пробіли на ``None``."""
        if isinstance(value, str):
            return value.strip() or None
        return value
