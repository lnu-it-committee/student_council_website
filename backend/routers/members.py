"""API-маршрути для учасників Студради (``/members``)."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from crud.member import create_member, delete_member, get_members, update_member
from database import get_db
from models.member import Member
from models.user import User
from routers.auth import get_current_user
from schemas.member import MemberCreate, MemberResponse, MemberUpdate

router = APIRouter(prefix="/members", tags=["members"])

DbSession = Annotated[AsyncSession, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]


@router.get("", response_model=list[MemberResponse])
async def list_members(db: DbSession) -> list[Member]:
    """Повертає всіх учасників Студради (публічний ендпоінт)."""
    return await get_members(db)


@router.post(
    "",
    response_model=MemberResponse,
    status_code=status.HTTP_201_CREATED,
    responses={401: {"description": "Необхідна авторизація"}},
)
async def create_member_item(
    payload: MemberCreate,
    db: DbSession,
    _current_user: CurrentUser,
) -> Member:
    """Додає нового учасника Студради."""
    return await create_member(db, payload)


@router.patch(
    "/{id}",
    response_model=MemberResponse,
    responses={
        401: {"description": "Необхідна авторизація"},
        404: {"description": "Учасника не знайдено"},
    },
)
async def update_member_item(
    id: int,
    payload: MemberUpdate,
    db: DbSession,
    _current_user: CurrentUser,
) -> Member:
    """Частково оновлює дані учасника Студради."""
    member = await update_member(db, id, payload)
    if member is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Учасника не знайдено",
        )
    return member


@router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        401: {"description": "Необхідна авторизація"},
        404: {"description": "Учасника не знайдено"},
    },
)
async def delete_member_item(
    id: int,
    db: DbSession,
    _current_user: CurrentUser,
) -> None:
    """Видаляє учасника Студради."""
    deleted = await delete_member(db, id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Учасника не знайдено",
        )
