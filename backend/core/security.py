"""Хешування паролів (``bcrypt``) та робота з JWT-токенами (``PyJWT``)."""

from datetime import UTC, datetime, timedelta
from typing import Any

import bcrypt
import jwt
from jwt import PyJWTError

from config import settings


class TokenValidationError(Exception):
    """Виняток, коли JWT-токен невалідний, пошкоджений або прострочений."""


def hash_password(password: str) -> str:
    """Повертає безпечний ``bcrypt``-хеш відкритого пароля."""
    hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Перевіряє відповідність відкритого пароля збереженому ``bcrypt``-хешу."""
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            hashed_password.encode("utf-8"),
        )
    except ValueError:
        return False


def create_access_token(
    subject: str,
    expires_delta: timedelta | None = None,
) -> str:
    """Генерує підписаний JWT access-токен із ідентифікатором користувача в ``sub``."""
    now = datetime.now(UTC)
    expire = now + (
        expires_delta
        if expires_delta is not None
        else timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    payload: dict[str, Any] = {
        "sub": subject,
        "iat": now,
        "exp": expire,
    }
    return jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )


def decode_access_token(token: str) -> dict[str, Any]:
    """Декодує та перевіряє підпис і термін дії JWT-токена.

    Підіймає ``TokenValidationError``, якщо токен прострочений або невалідний.
    """
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
        )
    except PyJWTError as exc:
        raise TokenValidationError("Невалідний або прострочений токен") from exc

    sub = payload.get("sub")
    if not isinstance(sub, str) or not sub.strip():
        raise TokenValidationError("У токені відсутній ідентифікатор користувача")
    return payload
