from fastapi import APIRouter, HTTPException, status

from crud.member import create_member, delete_member, get_members, update_member
from models.member import Member
from routers.dependencies import (
    CurrentUser,
    DbSession,
    LimitQuery,
    PositiveInt32Path,
    SkipQuery,
)
from schemas.member import MemberCreate, MemberResponse, MemberUpdate

router = APIRouter(prefix="/members", tags=["members"])


@router.get("", response_model=list[MemberResponse])
async def list_members(
    db: DbSession,
    skip: SkipQuery = 0,
    limit: LimitQuery = 100,
) -> list[Member]:
    return await get_members(db, skip=skip, limit=limit)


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
    id: PositiveInt32Path,
    payload: MemberUpdate,
    db: DbSession,
    _current_user: CurrentUser,
) -> Member:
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
    id: PositiveInt32Path,
    db: DbSession,
    _current_user: CurrentUser,
) -> None:
    deleted = await delete_member(db, id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Учасника не знайдено",
        )
