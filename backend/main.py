"""Точка входу FastAPI-застосунку сайту Студради.

Тут створюється екземпляр ``FastAPI``, підключаються middleware
та реєструються ендпоінти. Запуск: ``uvicorn main:app --reload``.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings

app = FastAPI(title="StudRada Site")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health():
    """Перевірка стану сервісу (health check).

    Використовується Docker/CI та фронтендом, щоб переконатися,
    що бекенд запущений і відповідає. Завжди повертає ``{"status": "ok"}``.
    """
    return {"status": "ok"}
