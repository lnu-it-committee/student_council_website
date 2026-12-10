"""Pydantic-схеми для новин та анонсів подій.

Використовуються роутером ``routers/news.py`` для перевірки вхідних даних
при ручному створенні постів з адмін-панелі та серіалізації відповідей клієнту.
"""

from datetime import UTC, datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator

from models.news import NewsSource

NonEmptyTitle = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=500),
]
NonEmptyContent = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1),
]


class NewsCreate(BaseModel):
    """Схема для ручного створення новини або анонсу події з адмін-панелі.

    Атрибути:
        title: Заголовок новини або події (від 1 до 500 символів).
        content: Основний текст новини.
        image_url: Опціональне посилання на зображення (до 2048 символів).
        event_date: Опціональна дата та час проведення події (для анонсів).
    """

    title: NonEmptyTitle
    content: NonEmptyContent
    image_url: str | None = Field(default=None, max_length=2048)
    event_date: datetime | None = None

    @field_validator("image_url", mode="before")
    @classmethod
    def normalize_image_url(cls, value: str | None) -> str | None:
        """Перетворює порожній рядок або пробіли в ``image_url`` на ``None``."""
        if isinstance(value, str):
            stripped = value.strip()
            return stripped or None
        return value

    @field_validator("event_date", mode="after")
    @classmethod
    def ensure_timezone_aware(cls, value: datetime | None) -> datetime | None:
        """Додає часову зону UTC, якщо клієнт передав наївну дату без часової зони.

        Драйвер ``asyncpg`` вимагає timezone-aware ``datetime`` для колонок
        ``TIMESTAMP WITH TIME ZONE``.
        """
        if value is not None and value.tzinfo is None:
            return value.replace(tzinfo=UTC)
        return value


class NewsResponse(BaseModel):
    """Схема відповіді клієнту з даними новини або події.

    Атрибути:
        id: Унікальний ідентифікатор запису в базі даних.
        title: Заголовок новини.
        content: Повний текст новини.
        image_url: Посилання на зображення або ``None``.
        event_date: Дата й час події або ``None``.
        published_at: Дата й час публікації запису.
        source: Джерело новини (``manual``, ``telegram`` або ``website``).
        source_url: Посилання на оригінальний пост або ``None``.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    content: str
    image_url: str | None
    event_date: datetime | None
    published_at: datetime
    source: NewsSource
    source_url: str | None
