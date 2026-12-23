from fastapi import APIRouter, HTTPException, status

from crud.user import (
    DuplicateEmailError,
    create_user,
    delete_user,
    get_user_by_id,
    get_users,
)
from models.user import User
from routers.dependencies import (
    CurrentUser,
    DbSession,
    LimitQuery,
    PositiveInt32Path,
    SkipQuery,
)
from schemas.user import AdminCreate, UserResponse

router = APIRouter(prefix="/admins", tags=["admins"])


@router.get(
    "",
    response_model=list[UserResponse],
    responses={401: {"description": "Необхідна авторизація"}},
)
async def list_admins(
    db: DbSession,
    _current_user: CurrentUser,
    skip: SkipQuery = 0,
    limit: LimitQuery = 100,
) -> list[User]:
    return await get_users(db, skip=skip, limit=limit)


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
async def delete_admin(id: PositiveInt32Path, db: DbSession, current_user: CurrentUser) -> None:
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
