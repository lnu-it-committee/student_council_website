"""Точка входу FastAPI-застосунку сайту Студради.

Тут створюється екземпляр ``FastAPI``, підключаються middleware
та реєструються ендпоінти. Запуск: ``uvicorn main:app --reload``.
"""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from config import settings
from database import close_db, engine
from models import Base
from routers.auth import router as auth_router
from routers.news import router as news_router


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None, None]:
    """Автоматично створює таблиці при старті та закриває з'єднання з БД при зупинці."""
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    except Exception:
        pass
    yield
    await close_db()


app = FastAPI(title="StudRada Site", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(news_router)


@app.get("/health")
async def health() -> dict[str, str]:
    """Перевірка стану сервісу та з'єднання з базою даних (health check)."""
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        return {"status": "ok", "database": "connected"}
    except Exception:
        return {"status": "ok", "database": "disconnected"}
