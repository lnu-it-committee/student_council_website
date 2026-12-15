"""Конфігурація бекенду.

Усі налаштування читаються зі змінних оточення (або з файлу ``.env``)
через ``pydantic-settings``. Завдяки цьому одні й ті самі файли коду
працюють і локально, і в Docker, і на продакшені — змінюються лише
значення змінних оточення.
"""

import json
from typing import Annotated

from pydantic import Field, PostgresDsn, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    """Глобальні налаштування застосунку.

    Атрибути:
        DATABASE_URL: Рядок підключення до PostgreSQL (локальний Docker або Supabase).
        ECHO_DB: Якщо ``True`` — SQLAlchemy виводить усі SQL-запити в лог.
            Корисно для налагодження, на продакшені має бути ``False``.
        CORS_ORIGINS: Список доменів (Origins), яким дозволено звертатися
            до API з браузера. Потрібен через політику CORS: браузер блокує
            запити фронтенду (``localhost:3000``) до бекенду (``localhost:8000``),
            якщо бекенд явно не дозволив цей origin.

            За замовчуванням дозволено лише ``http://localhost:3000`` —
            адресу Next.js під час локальної розробки. На релізі сюди
            підставляється реальний домен сайту через змінну оточення, напр.::

                CORS_ORIGINS=https://studrada.example.com,https://www.studrada.example.com

            Формат — рядок з адресами через кому (пробіли ігноруються).
            Також підтримується JSON-масив: ``["https://a.com","https://b.com"]``.
        JWT_SECRET_KEY: Секретний ключ для підпису JWT-токенів (мінімум 32 символи
            для ``HS256``). На продакшені обов'язково задається через ``.env``.
        JWT_ALGORITHM: Алгоритм підпису JWT-токенів (за замовчуванням ``HS256``).
        ACCESS_TOKEN_EXPIRE_MINUTES: Час життя access-токена у хвилинах
            (за замовчуванням ``1440`` — 24 години).
        INIT_ADMIN_CHAIR_EMAIL / INIT_ADMIN_CHAIR_PASSWORD: Базовий акаунт
            Голови Студради.
        INIT_ADMIN_IT_HEAD_EMAIL / INIT_ADMIN_IT_HEAD_PASSWORD: Базовий акаунт
            Голови ІТ-комітету.
        INIT_ADMIN_FACULTY_EMAIL / INIT_ADMIN_FACULTY_PASSWORD: Загальний
            акаунт факультету.

            Ці три акаунти автоматично створюються при старті застосунку
            (``core/init_admins.py``), якщо такого email ще немає в таблиці
            ``users``. Паролів за замовчуванням навмисно немає: якщо для
            акаунта не задано email або пароль, він просто не створюється
            (у лог пишеться попередження). Порожній рядок вважається
            «не задано» — щоб змінна виду ``INIT_ADMIN_CHAIR_PASSWORD=``
            не створила акаунт з порожнім паролем.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    DATABASE_URL: PostgresDsn = PostgresDsn(
        "postgresql+asyncpg://postgres:postgres@localhost:5432/student_council"
    )
    ECHO_DB: bool = False

    CORS_ORIGINS: Annotated[list[str], NoDecode] = ["http://localhost:3000"]

    JWT_SECRET_KEY: str = "dev-only-secret-key-change-in-production-32chars"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    TELEGRAM_BOT_TOKEN: str | None = None
    TELEGRAM_ADMIN_CHAT_ID: str | None = None

    WP_API_URL: str = (
        "https://ami.lnu.edu.ua/wp-json/wp/v2/posts?_embed&per_page=5"
    )
    TELEGRAM_CHANNEL: str = "ami_lnu"
    NEWS_SYNC_INTERVAL_MINUTES: int = Field(default=30, ge=1)

    INIT_ADMIN_CHAIR_EMAIL: str | None = None
    INIT_ADMIN_CHAIR_PASSWORD: str | None = None
    INIT_ADMIN_IT_HEAD_EMAIL: str | None = None
    INIT_ADMIN_IT_HEAD_PASSWORD: str | None = None
    INIT_ADMIN_FACULTY_EMAIL: str | None = None
    INIT_ADMIN_FACULTY_PASSWORD: str | None = None

    @field_validator(
        "INIT_ADMIN_CHAIR_EMAIL",
        "INIT_ADMIN_CHAIR_PASSWORD",
        "INIT_ADMIN_IT_HEAD_EMAIL",
        "INIT_ADMIN_IT_HEAD_PASSWORD",
        "INIT_ADMIN_FACULTY_EMAIL",
        "INIT_ADMIN_FACULTY_PASSWORD",
        mode="before",
    )
    @classmethod
    def blank_to_none(cls, value: str | None) -> str | None:
        """Перетворює порожнє значення змінної оточення (або самі пробіли) на ``None``."""
        if isinstance(value, str) and not value.strip():
            return None
        return value

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: str | list[str]) -> list[str]:
        """Перетворює значення ``CORS_ORIGINS`` зі змінної оточення на список.

        Приймає:
            - рядок через кому: ``"http://localhost:3000, https://site.com"``;
            - JSON-масив у рядку: ``'["http://localhost:3000"]'``;
            - вже готовий список (коли значення задано в коді).

        Поле ``CORS_ORIGINS`` позначене ``NoDecode``: це вимикає стандартний
        JSON-парсинг ``pydantic-settings`` для списків, щоб у змінній оточення
        можна було писати простий список через кому. Розбір робить цей валідатор.

        Повертає список origin-ів без зайвих пробілів, порожніх елементів
        та кінцевого ``/`` (браузер надсилає заголовок ``Origin`` без слеша
        в кінці, тому ``https://site.com/`` ніколи б не збігся).
        """
        if isinstance(value, str):
            raw = value.strip()
            if raw.startswith("["):
                items = json.loads(raw)
            else:
                items = raw.split(",")
        else:
            items = value

        return [str(item).strip().rstrip("/") for item in items if str(item).strip()]


settings: Settings = Settings()
