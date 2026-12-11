from fastapi import APIRouter, HTTPException, status

from crud.news import (
    DuplicateNewsError,
    create_news,
    delete_news,
    get_news_by_id,
    get_news_list,
)
from models.news import News
from routers.dependencies import (
    CurrentUser,
    DbSession,
    LimitQuery,
    PositiveInt32Path,
    SkipQuery,
)
from schemas.news import NewsCreate, NewsResponse

router = APIRouter(prefix="/news", tags=["news"])


@router.get("", response_model=list[NewsResponse])
async def list_news(
    db: DbSession,
    skip: SkipQuery = 0,
    limit: LimitQuery = 50,
) -> list[News]:
    return await get_news_list(db, skip=skip, limit=limit)


@router.get(
    "/{id}",
    response_model=NewsResponse,
    responses={404: {"description": "Новину не знайдено"}},
)
async def retrieve_news(id: PositiveInt32Path, db: DbSession) -> News:
    news = await get_news_by_id(db, id)
    if news is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Новину не знайдено",
        )
    return news


@router.post(
    "",
    response_model=NewsResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        401: {"description": "Необхідна авторизація"},
        409: {"description": "Дублікат новини"},
    },
)
async def create_news_item(
    payload: NewsCreate,
    db: DbSession,
    _current_user: CurrentUser,
) -> News:
    try:
        return await create_news(db, payload)
    except DuplicateNewsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc


@router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        401: {"description": "Необхідна авторизація"},
        404: {"description": "Новину не знайдено"},
    },
)
async def delete_news_item(
    id: PositiveInt32Path,
    db: DbSession,
    _current_user: CurrentUser,
) -> None:
    deleted = await delete_news(db, id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Новину не знайдено",
        )
