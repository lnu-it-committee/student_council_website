"""CRUD-функції для роботи з таблицею новин та подій (``news``).

Містить операції читання, створення (із захистом від дублікатів за
нормалізованим заголовком і текстом через ``content_hash``) та видалення записів.
"""

import hashlib
import re

from sqlalchemy import and_, func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from models.news import News, NewsSource
from schemas.news import NewsCreate

UNIQUE_VIOLATION_PGCODE = "23505"

_NON_WORD_RE = re.compile(r"[^\w\s]", flags=re.UNICODE)
_WHITESPACE_RE = re.compile(r"\s+")


class DuplicateNewsError(Exception):
    """Виняток при спробі створити новину, яка вже існує в базі даних."""


def normalize_text(text: str) -> str:
    """Нормалізує рядок для порівняння та пошуку дублікатів.

    Зводить текст до нижнього регістру, прибирає розділові знаки та зайві
    пробіли. Якщо рядок складається лише зі спецсимволів, зберігає їх без
    зайвих пробілів, щоб різні символьні рядки не зливалися в порожній.
    """
    lowered = text.casefold()
    cleaned = _WHITESPACE_RE.sub(" ", _NON_WORD_RE.sub(" ", lowered)).strip()
    if cleaned:
        return cleaned
    return _WHITESPACE_RE.sub(" ", lowered).strip()


def compute_content_hash(title: str, content: str) -> str:
    """Обчислює SHA-256 хеш (64 hex-символи) нормалізованого заголовка й тексту."""
    normalized = f"{normalize_text(title)}\n{normalize_text(content)}"
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


async def get_news_list(
    db: AsyncSession,
    *,
    skip: int = 0,
    limit: int = 50,
) -> list[News]:
    """Повертає список новин та подій, відсортований від найновіших до найстаріших."""
    stmt = select(News).order_by(News.published_at.desc(), News.id.desc()).offset(skip).limit(limit)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_news_by_id(db: AsyncSession, news_id: int) -> News | None:
    """Повертає одну новину за її ``id`` або ``None``, якщо запис не знайдено."""
    result = await db.execute(select(News).where(News.id == news_id))
    return result.scalar_one_or_none()


async def find_duplicate_news(
    db: AsyncSession,
    *,
    title: str,
    content: str,
    content_hash: str,
) -> News | None:
    """Перевіряє, чи вже є в базі новина з таким самим нормалізованим вмістом."""
    duplicate_filter = or_(
        News.content_hash == content_hash,
        and_(
            News.content_hash.is_(None),
            func.lower(func.trim(News.title)) == title.strip().lower(),
            func.lower(func.trim(News.content)) == content.strip().lower(),
        ),
    )
    stmt = select(News).where(duplicate_filter).limit(1)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def create_news(db: AsyncSession, data: NewsCreate) -> News:
    """Створює нову новину або анонс події вручну (``source="manual"``).

    Перед збереженням обчислює нормалізований ``content_hash`` і перевіряє
    відсутність дубліката в таблиці ``news``. Якщо дублікат знайдено —
    підіймає ``DuplicateNewsError``.
    """
    content_hash = compute_content_hash(data.title, data.content)
    existing = await find_duplicate_news(
        db,
        title=data.title,
        content=data.content,
        content_hash=content_hash,
    )
    if existing is not None:
        raise DuplicateNewsError("Новина з таким заголовком і текстом уже існує")

    news = News(
        title=data.title,
        content=data.content,
        image_url=data.image_url,
        event_date=data.event_date,
        source=NewsSource.MANUAL,
        source_url=None,
        external_id=None,
        content_hash=content_hash,
    )
    db.add(news)
    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        if getattr(exc.orig, "pgcode", None) == UNIQUE_VIOLATION_PGCODE:
            raise DuplicateNewsError("Новина з таким заголовком і текстом уже існує") from exc
        raise
    await db.refresh(news)
    return news


async def delete_news(db: AsyncSession, news_id: int) -> bool:
    """Видаляє новину за ``id``. Повертає ``True``, якщо видалено, або ``False``."""
    news = await get_news_by_id(db, news_id)
    if news is None:
        return False
    await db.delete(news)
    await db.commit()
    return True
