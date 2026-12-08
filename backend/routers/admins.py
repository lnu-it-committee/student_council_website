"""Роутер керування адміністраторами (``/admins``).

Публічної реєстрації на сайті немає: нових адміністраторів (напр. голову
пресцентру) додають уже наявні адміни через адмін-панель. Тому всі
ендпоінти тут закриті JWT-авторизацією (``get_current_user``) — без
валідного токена відповідь ``401``.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from crud.user import (
    DuplicateEmailError,
    create_user,
    delete_user,
    get_user_by_id,
    get_users,
)
from database import get_db
from models.user import User
from routers.auth import get_current_user
from schemas.user import AdminCreate, UserResponse

router = APIRouter(prefix="/admins", tags=["admins"])

DbSession = Annotated[AsyncSession, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]


@router.get(
    "",
    response_model=list[UserResponse],
    responses={401: {"description": "Необхідна авторизація"}},
)
async def list_admins(db: DbSession, _current_user: CurrentUser) -> list[User]:
    """Повертає список усіх адміністраторів (``id``, ``email``, ``full_name``, ``role``,
    ``is_active``). Хеш пароля у відповідь ніколи не потрапляє."""
    return await get_users(db)


@router.post(
    "",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        401: {"description": "Необхідна авторизація"},
        409: {"description": "Адміністратор з таким email уже існує"},
    },
)
async def create_admin(
    payload: AdminCreate,
    db: DbSession,
    _current_user: CurrentUser,
) -> User:
    """Додає нового адміністратора.

    Достатньо передати ``email`` і ``password`` (саме так робить адмін-панель),
    ``full_name`` і ``role`` — опціональні. Пароль хешується ``bcrypt``,
    новий акаунт одразу активний, тож під ним можна відразу увійти через
    ``POST /auth/login``. Якщо email уже зайнятий — ``409 Conflict``.
    """
    try:
        return await create_user(
            db,
            email=payload.email,
            password=payload.password,
            full_name=payload.full_name,
            role=payload.role,
        )
    except DuplicateEmailError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc


@router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        400: {"description": "Не можна видалити власний акаунт"},
        401: {"description": "Необхідна авторизація"},
        404: {"description": "Адміністратора не знайдено"},
    },
)
async def delete_admin(id: int, db: DbSession, current_user: CurrentUser) -> None:
    """Видаляє адміністратора за ``id``.

    Видалити власний акаунт не можна (``400 Bad Request``): так адмін не
    залишиться випадково без доступу, і в системі завжди лишається
    щонайменше один активний адміністратор — той, хто виконує запит.
    """
    if id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Не можна видалити власний акаунт",
        )

    user = await get_user_by_id(db, id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Адміністратора не знайдено",
        )

    await delete_user(db, user)
