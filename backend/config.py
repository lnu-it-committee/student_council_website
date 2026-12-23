"""Конфігурація бекенду.

Усі налаштування читаються зі змінних оточення (або з файлу ``.env``)
через ``pydantic-settings``. Завдяки цьому одні й ті самі файли коду
працюють і локально, і в Docker, і на продакшені — змінюються лише
значення змінних оточення.
"""

import json
from typing import Annotated, Self

from pydantic import Field, PostgresDsn, field_validator, model_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

DEFAULT_JWT_SECRET_KEY = "dev-only-secret-key-change-in-production-32chars"
ALLOWED_JWT_ALGORITHMS = frozenset({"HS256", "HS384", "HS512"})
MIN_JWT_SECRET_BYTES = 32


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    ENVIRONMENT: str = "development"

    DATABASE_URL: PostgresDsn = PostgresDsn(
        "postgresql+asyncpg://postgres:postgres@localhost:5432/student_council"
    )
    ECHO_DB: bool = False

    CORS_ORIGINS: Annotated[list[str], NoDecode] = ["http://localhost:3000"]

    JWT_SECRET_KEY: str = DEFAULT_JWT_SECRET_KEY
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=1440, ge=1)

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

    @field_validator("ENVIRONMENT", mode="before")
    @classmethod
    def normalize_environment(cls, value: str) -> str:
        if isinstance(value, str):
            return value.strip().lower() or "development"
        return value

    @field_validator(
        "TELEGRAM_BOT_TOKEN",
        "TELEGRAM_ADMIN_CHAT_ID",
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
        if isinstance(value, str) and not value.strip():
            return None
        return value

    @field_validator("JWT_ALGORITHM", mode="before")
    @classmethod
    def validate_jwt_algorithm(cls, value: str) -> str:
        if not isinstance(value, str):
            raise ValueError("JWT_ALGORITHM має бути рядком")
        normalized = value.strip().upper()
        if normalized not in ALLOWED_JWT_ALGORITHMS:
            raise ValueError("Непідтримуваний алгоритм підпису JWT")
        return normalized

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: str | list[str]) -> list[str]:
        if isinstance(value, str):
            raw = value.strip()
            if raw.startswith("["):
                try:
                    items = json.loads(raw)
                except json.JSONDecodeError as exc:
                    raise ValueError("Некоректний JSON у CORS_ORIGINS") from exc
                if not isinstance(items, list):
                    raise ValueError("CORS_ORIGINS у форматі JSON має бути списком")
            else:
                items = raw.split(",")
        elif isinstance(value, list):
            items = value
        else:
            raise ValueError("CORS_ORIGINS має бути списком або рядком")

        return [str(item).strip().rstrip("/") for item in items if str(item).strip()]

    @model_validator(mode="after")
    def validate_production_security(self) -> Self:
        if self.ENVIRONMENT == "production":
            if (
                self.JWT_SECRET_KEY == DEFAULT_JWT_SECRET_KEY
                or len(self.JWT_SECRET_KEY.encode("utf-8")) < MIN_JWT_SECRET_BYTES
            ):
                raise ValueError(
                    "У production необхідно задати надійний JWT_SECRET_KEY (щонайменше 32 байти)"
                )
            if "*" in self.CORS_ORIGINS:
                raise ValueError("У production заборонено '*' у CORS_ORIGINS")
        return self


settings: Settings = Settings()
