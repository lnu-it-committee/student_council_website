"""Pydantic-схеми для автентифікації та моделі адміністратора (``User``)."""

import re
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator
from pydantic_core import PydanticCustomError

NonEmptyPassword = Annotated[str, StringConstraints(min_length=1)]

ADMIN_PASSWORD_MIN_LENGTH = 8
BCRYPT_MAX_PASSWORD_BYTES = 72
EMAIL_MAX_LENGTH = 254
_EMAIL_LOCAL_RE = re.compile(r"[a-z0-9!#$%&'*+/=?^_`{|}~-]+(?:\.[a-z0-9!#$%&'*+/=?^_`{|}~-]+)*")
_EMAIL_DOMAIN_LABEL_RE = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?")


def is_valid_email(email: str) -> bool:
    """Перевіряє, що ``email`` (уже в нижньому регістрі) має коректний формат.

    Перевірка свідомо сувора, бо цей email потім використовується для входу:
        - рівно один символ ``@``, загальна довжина до 254 символів;
        - локальна частина (до ``@``) — латинські літери, цифри та дозволені
          спецсимволи; крапка не може стояти на початку, в кінці чи двічі
          поспіль (``a..b@x.com`` відхиляється);
        - домен складається щонайменше з двох частин через крапку, кожна
          частина — літери, цифри й дефіс (не на краях), без порожніх частин
          (``a@.com``, ``a@b..c``, ``a@b.c.`` відхиляються);
        - пробіли й керуючі символи (зокрема нульовий байт ``\\x00``, на якому
          PostgreSQL повертає помилку) не проходять жодне з правил вище.
    """
    if len(email) > EMAIL_MAX_LENGTH or email.count("@") != 1:
        return False
    local, domain = email.split("@")
    if not _EMAIL_LOCAL_RE.fullmatch(local):
        return False
    labels = domain.split(".")
    return len(labels) >= 2 and all(_EMAIL_DOMAIN_LABEL_RE.fullmatch(label) for label in labels)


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
            Формат перевіряє ``is_valid_email``.
        password: Пароль у відкритому вигляді (у базі зберігається лише
            ``bcrypt``-хеш). Мінімум 8 символів і не з самих пробілів — так
            само, як для базових акаунтів із ``.env``. Максимум 72 байти — це
            межа алгоритму ``bcrypt``: довший пароль ``bcrypt`` відхиляє з
            помилкою, тому краще одразу повернути зрозумілу ``422``, а не ``500``.

    Помилки валідації підіймаються як ``PydanticCustomError``, а не
    ``ValueError``: тоді в ``msg`` немає службового префікса
    ``"Value error, "`` і адмін-панель показує користувачу чистий текст.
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
            raise PydanticCustomError("email_type", "Email має бути рядком")
        email = value.strip().lower()
        if not is_valid_email(email):
            raise PydanticCustomError("email_format", "Некоректний email")
        return email

    @field_validator("password")
    @classmethod
    def check_password_length(cls, value: str) -> str:
        """Перевіряє довжину пароля (8 символів – 72 байти) і що він не з самих пробілів."""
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
        """Перетворює порожній рядок або пробіли на ``None``."""
        if isinstance(value, str):
            return value.strip() or None
        return value
