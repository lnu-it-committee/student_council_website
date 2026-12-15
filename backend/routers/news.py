"""API-маршрути для роботи з новинами та анонсами подій (``/news``)."""

import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from crud.news import (
    DuplicateNewsError,
    create_news,
    delete_news,
    get_news_by_id,
    get_news_list,
)
from database import get_db
from models.news import News
from models.user import User
from routers.auth import get_current_user
from schemas.news import NewsCreate, NewsResponse
from services.news_sync import sync_news

router = APIRouter(prefix="/news", tags=["news"])
logger = logging.getLogger(__name__)

DbSession = Annotated[AsyncSession, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]


@router.get("", response_model=list[NewsResponse])
async def list_news(
    db: DbSession,
    skip: Annotated[int, Query(ge=0, description="Кількість записів для пропуску")] = 0,
    limit: Annotated[
        int,
        Query(ge=1, le=200, description="Максимальна кількість записів у відповіді"),
    ] = 50,
) -> list[News]:
    """Повертає список новин та подій, відсортований за датою публікації (спочатку нові)."""
    return await get_news_list(db, skip=skip, limit=limit)


@router.get(
    "/{id}",
    response_model=NewsResponse,
    responses={404: {"description": "Новину не знайдено"}},
)
async def retrieve_news(id: int, db: DbSession) -> News:
    """Повертає детальну інформацію про новину або подію за її ``id``."""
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
    """Створює нову новину або анонс події вручну (``source="manual"``)."""
    try:
        return await create_news(db, payload)
    except DuplicateNewsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc


@router.post(
    "/sync",
    responses={401: {"description": "Необхідна авторизація"}},
)
async def sync_news_items(
    db: DbSession,
    _current_user: CurrentUser,
) -> dict[str, int]:
    """Синхронізує новини з офіційного сайту та Telegram-каналу."""
    try:
        stats = await sync_news(db)
        await db.commit()
        return stats
    except Exception as exc:
        await db.rollback()
        logger.exception("Не вдалося завершити ручну синхронізацію новин")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Не вдалося синхронізувати новини",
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
    id: int,
    db: DbSession,
    _current_user: CurrentUser,
) -> None:
    """Видаляє новину або подію за її ``id``."""
    deleted = await delete_news(db, id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Новину не знайдено",
        )
