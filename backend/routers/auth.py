from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from core.rate_limit import login_rate_limiter
from core.security import (
    DUMMY_PASSWORD_HASH,
    TokenValidationError,
    create_access_token,
    decode_access_token,
    verify_password_async,
)
from crud.user import get_user_by_email, get_user_by_id
from database import get_db
from models.user import User
from schemas.common import PG_INT32_MAX
from schemas.user import LoginRequest, TokenResponse

router = APIRouter(prefix="/auth", tags=["auth"])

bearer_scheme = HTTPBearer(auto_error=False)
DbSession = Annotated[AsyncSession, Depends(get_db)]
BearerCredentials = Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)]

_UNAUTHORIZED_HEADERS = {"WWW-Authenticate": "Bearer"}


def _unauthorized(detail: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers=_UNAUTHORIZED_HEADERS,
    )


async def get_current_user(
    credentials: BearerCredentials,
    db: DbSession,
) -> User:
    if credentials is None or not credentials.credentials:
        raise _unauthorized("Необхідна авторизація")

    try:
        payload = decode_access_token(credentials.credentials)
    except TokenValidationError as exc:
        raise _unauthorized("Невалідний або прострочений токен") from exc

    sub = payload.get("sub")
    if not isinstance(sub, str) or not sub:
        raise _unauthorized("Невалідний токен")

    if sub.isascii() and sub.isdigit():
        user_id = int(sub)
        if not (1 <= user_id <= PG_INT32_MAX):
            raise _unauthorized("Невалідний токен")
        user = await get_user_by_id(db, user_id)
    else:
        user = await get_user_by_email(db, sub)

    if user is None or not user.is_active:
        raise _unauthorized("Користувача не знайдено або акаунт неактивний")

    return user


@router.post(
    "/login",
    response_model=TokenResponse,
    responses={
        401: {"description": "Невірний email або пароль"},
        429: {"description": "Забагато запитів"},
    },
)
async def login(
    payload: LoginRequest,
    db: DbSession,
    _rate_limit: Annotated[None, Depends(login_rate_limiter)],
) -> TokenResponse:
    user = await get_user_by_email(db, payload.email)
    hashed = user.hashed_password if user is not None else DUMMY_PASSWORD_HASH
    password_ok = await verify_password_async(payload.password, hashed)
    if user is None or not password_ok or not user.is_active:
        raise _unauthorized("Невірний email або пароль")

    access_token = create_access_token(subject=str(user.id))
    return TokenResponse(access_token=access_token, token_type="bearer")
