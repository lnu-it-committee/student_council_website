"""Роутер автентифікації (``/auth``) та залежність ``get_current_user``."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from core.security import (
    TokenValidationError,
    create_access_token,
    decode_access_token,
    verify_password,
)
from database import get_db
from models.user import User
from schemas.user import LoginRequest, TokenResponse

router = APIRouter(prefix="/auth", tags=["auth"])

bearer_scheme = HTTPBearer(auto_error=False)
DbSession = Annotated[AsyncSession, Depends(get_db)]
BearerCredentials = Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)]

_UNAUTHORIZED_HEADERS = {"WWW-Authenticate": "Bearer"}


def _unauthorized(detail: str) -> HTTPException:
    """Формує стандартну помилку ``401 Unauthorized`` із заголовком ``Bearer``."""
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers=_UNAUTHORIZED_HEADERS,
    )


async def get_current_user(
    credentials: BearerCredentials,
    db: DbSession,
) -> User:
    """Перевіряє JWT-токен у заголовку ``Authorization`` і повертає активного адміна.

    Повертає ``401 Unauthorized``, якщо токен відсутній, пошкоджений,
    прострочений або користувач не існує чи деактивований.
    """
    if credentials is None or not credentials.credentials:
        raise _unauthorized("Необхідна авторизація")

    try:
        payload = decode_access_token(credentials.credentials)
    except TokenValidationError as exc:
        raise _unauthorized("Невалідний або прострочений токен") from exc

    sub = str(payload["sub"])
    if sub.isdigit():
        stmt = select(User).where(User.id == int(sub))
    else:
        stmt = select(User).where(func.lower(User.email) == sub.lower())

    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    if user is None or not user.is_active:
        raise _unauthorized("Користувача не знайдено або акаунт неактивний")

    return user


@router.post(
    "/login",
    response_model=TokenResponse,
    responses={401: {"description": "Невірний email або пароль"}},
)
async def login(payload: LoginRequest, db: DbSession) -> TokenResponse:
    """Автентифікує адміністратора за email і паролем та видає JWT access-токен."""
    result = await db.execute(
        select(User).where(func.lower(User.email) == payload.email),
    )
    user = result.scalar_one_or_none()
    if (
        user is None
        or not verify_password(payload.password, user.hashed_password)
        or not user.is_active
    ):
        raise _unauthorized("Невірний email або пароль")

    access_token = create_access_token(subject=str(user.id))
    return TokenResponse(access_token=access_token, token_type="bearer")
