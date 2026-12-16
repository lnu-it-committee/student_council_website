import asyncio
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text

from config import settings
from core.errors import validation_exception_handler
from core.init_admins import init_base_admins
from core.logging_setup import setup_logging
from database import close_db, engine
from routers.admins import router as admins_router
from routers.auth import router as auth_router
from routers.documents import router as documents_router
from routers.feedback import router as feedback_router
from routers.members import router as members_router
from routers.news import router as news_router

setup_logging()


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None, None]:
    await init_base_admins()
    yield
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
