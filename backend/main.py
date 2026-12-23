import asyncio
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text

from config import settings
from core.errors import validation_exception_handler
from core.init_admins import init_base_admins
from core.logging_setup import setup_logging
from database import SessionLocal, close_db, engine
from routers.admins import router as admins_router
from routers.auth import router as auth_router
from routers.documents import router as documents_router
from routers.feedback import router as feedback_router
from routers.members import router as members_router
from routers.news import router as news_router
from services.news_sync import sync_news

setup_logging()
logger = logging.getLogger(__name__)


async def _periodic_news_sync() -> None:
    """Періодично синхронізує новини у власних сесіях БД."""
    while True:
        try:
            async with SessionLocal() as db:
                try:
                    stats = await sync_news(db)
                    await db.commit()
                    logger.info("Фонову синхронізацію новин завершено: %s", stats)
                except Exception:
                    await db.rollback()
                    logger.exception("Помилка фонової синхронізації новин")
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("Не вдалося відкрити сесію для синхронізації новин")
        await asyncio.sleep(settings.NEWS_SYNC_INTERVAL_MINUTES * 60)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None, None]:
    """Дії при старті та зупинці застосунку.

    При старті створює відсутні базові акаунти адміністраторів (Голова
    Студради, Голова ІТ-комітету, загальний акаунт факультету) з даних
    ``.env`` — див. ``core/init_admins.py`` — та запускає фонову синхронізацію
    новин. При зупинці скасовує фонове завдання й закриває пул з'єднань з базою.
    """
    await init_base_admins()
    sync_task = asyncio.create_task(_periodic_news_sync(), name="news-sync")
    try:
        yield
    finally:
        sync_task.cancel()
        try:
            await sync_task
        except asyncio.CancelledError:
            pass
        await close_db()


app = FastAPI(title="StudRada Site", lifespan=lifespan)
app.add_exception_handler(RequestValidationError, validation_exception_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(auth_router)
app.include_router(admins_router)
app.include_router(news_router)
app.include_router(documents_router)
app.include_router(feedback_router)
app.include_router(members_router)


@app.get("/health")
async def health() -> JSONResponse:
    try:

        async def _check_db() -> None:
            async with engine.connect() as conn:
                await conn.execute(text("SELECT 1"))

        await asyncio.wait_for(_check_db(), timeout=3.0)
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"status": "ok", "database": "connected"},
        )
    except Exception:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"status": "degraded", "database": "disconnected"},
        )
