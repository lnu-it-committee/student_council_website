"""Pydantic-схеми для автентифікації та моделі адміністратора (``User``)."""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints, field_validator

NonEmptyPassword = Annotated[str, StringConstraints(min_length=1)]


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
