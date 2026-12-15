"""Синхронізація новин з офіційного сайту факультету та Telegram."""

import asyncio
import hashlib
import logging
import re
import unicodedata
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from difflib import SequenceMatcher
from typing import Any
from urllib.parse import urlsplit

import httpx
from bs4 import BeautifulSoup
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from config import settings
from models.news import News, NewsSource

logger = logging.getLogger(__name__)
_SYNC_LOCK = asyncio.Lock()
_PHOTO_URL_RE = re.compile(r"url\(\s*(['\"]?)(.*?)\1\s*\)", re.IGNORECASE)
_MAX_POSTS_PER_SOURCE = 5


@dataclass(frozen=True)
class ParsedNews:
    """Новина, підготовлена парсером до збереження в БД."""

    title: str
    content: str
    published_at: datetime
    source: NewsSource
    source_url: str
    external_id: str
    image_url: str | None
    content_hash: str
    normalized_title: str
    normalized_content: str


def _normalize_text(value: str) -> str:
    """Залишає літери й цифри, видаляє емодзі/пунктуацію та стискає пробіли."""
    normalized: list[str] = []
    for character in value.casefold():
        category = unicodedata.category(character)
        if character.isspace():
            normalized.append(" ")
        elif category[0] in {"L", "N"}:
            normalized.append(character)
        elif category[0] == "M" and normalized:
            normalized.append(character)
        else:
            normalized.append(" ")
    return " ".join("".join(normalized).split())


def _content_fingerprint(title: str, content: str) -> tuple[str, str, str]:
    normalized_title = _normalize_text(title)
    normalized_content = _normalize_text(content[:200])
    combined = f"{normalized_title}\n{normalized_content}"
    content_hash = hashlib.sha256(combined.encode("utf-8")).hexdigest()
    return content_hash, normalized_title, normalized_content


def _html_to_text(markup: str, *, preserve_blocks: bool = False) -> str:
    soup = BeautifulSoup(markup, "html.parser")
    for line_break in soup.find_all("br"):
        line_break.replace_with("\n")
    if preserve_blocks:
        for element in soup.find_all(
            ["address", "article", "blockquote", "div", "h1", "h2", "h3",
             "li", "p", "section"]
        ):
            element.append("\n")
    text = soup.get_text(separator="", strip=False)
    lines = [line.strip() for line in text.splitlines()]
    return "\n".join(line for line in lines if line)


def _parse_datetime(value: str, *, assume_utc: bool = True) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None and assume_utc:
        parsed = parsed.replace(tzinfo=UTC)
    return parsed


def _safe_url(value: Any) -> str | None:
    if not isinstance(value, str) or len(value) > 2048:
        return None
    try:
        parsed = urlsplit(value.strip())
    except ValueError:
        return None
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return None
    return value.strip()


def _parse_wordpress_post(post: dict[str, Any]) -> ParsedNews:
    post_id = post["id"]
    title_markup = post.get("title", {}).get("rendered", "")
    content_markup = post.get("content", {}).get("rendered", "")
    title = _html_to_text(title_markup)[:500].strip()
    content = _html_to_text(content_markup, preserve_blocks=True)
    if not title or not content:
        raise ValueError("У записі WordPress відсутній заголовок або текст")

    date_value = post.get("date_gmt") or post.get("date")
    if not isinstance(date_value, str):
        raise ValueError("У записі WordPress відсутня дата")
    published_at = _parse_datetime(date_value)

    embedded = post.get("_embedded", {})
    media = embedded.get("wp:featuredmedia", []) if isinstance(embedded, dict) else []
    image_url = None
    if isinstance(media, list) and media and isinstance(media[0], dict):
        image_url = _safe_url(media[0].get("source_url"))

    source_url = _safe_url(post.get("link"))
    if source_url is None:
        raise ValueError("У записі WordPress відсутнє коректне посилання")

    content_hash, normalized_title, normalized_content = _content_fingerprint(
        title, content
    )
    return ParsedNews(
        title=title,
        content=content,
        published_at=published_at,
        source=NewsSource.WEBSITE,
        source_url=source_url,
        external_id=f"wp_{post_id}",
        image_url=image_url,
        content_hash=content_hash,
        normalized_title=normalized_title,
        normalized_content=normalized_content,
    )


def _parse_wordpress(payload: Any) -> tuple[list[ParsedNews], int]:
    if not isinstance(payload, list):
        raise ValueError("WordPress API повернув відповідь не у форматі списку")
    parsed_posts: list[ParsedNews] = []
    errors = 0
    for post in payload[:_MAX_POSTS_PER_SOURCE]:
        try:
            if not isinstance(post, dict):
                raise ValueError("Некоректний формат запису WordPress")
            parsed_posts.append(_parse_wordpress_post(post))
        except (AttributeError, KeyError, TypeError, ValueError) as exc:
            errors += 1
            logger.warning("Не вдалося розібрати запис WordPress: %s", exc)
    return parsed_posts, errors


def _parse_telegram(html: str, channel: str) -> tuple[list[ParsedNews], int, int]:
    soup = BeautifulSoup(html, "html.parser")
    parsed_posts: list[ParsedNews] = []
    errors = 0
    skipped = 0
    for card in soup.select(".tgme_widget_message"):
        post_path = card.get("data-post")
        post_id = post_path.rsplit("/", 1)[-1] if isinstance(post_path, str) else ""
        text_element = card.select_one(".tgme_widget_message_text")
        text = _html_to_text(str(text_element)) if text_element else ""
        if not text:
            skipped += 1
            continue
        if not post_id.isdigit():
            errors += 1
            logger.warning("Пропущено повідомлення Telegram з некоректним data-post")
            continue

        time_element = card.select_one("time[datetime]")
        published_value = time_element.get("datetime") if time_element else None
        if not isinstance(published_value, str):
            errors += 1
            logger.warning("У повідомленні Telegram %s відсутня дата", post_id)
            continue
        try:
            published_at = _parse_datetime(published_value)
        except ValueError:
            errors += 1
            logger.warning("Некоректна дата у повідомленні Telegram %s", post_id)
            continue

        lines = [line.strip() for line in text.splitlines() if line.strip()]
        title = lines[0][:500]
        content = "\n".join(lines[1:]) or text
        photo = card.select_one(".tgme_widget_message_photo_wrap")
        style = photo.get("style", "") if photo else ""
        image_match = _PHOTO_URL_RE.search(style)
        image_url = _safe_url(image_match.group(2)) if image_match else None

        content_hash, normalized_title, normalized_content = _content_fingerprint(
            title, content
        )
        parsed_posts.append(
            ParsedNews(
                title=title,
                content=content,
                published_at=published_at,
                source=NewsSource.TELEGRAM,
                source_url=f"https://t.me/{channel}/{post_id}",
                external_id=f"tg_{post_id}",
                image_url=image_url,
                content_hash=content_hash,
                normalized_title=normalized_title,
                normalized_content=normalized_content,
            )
        )
    parsed_posts.sort(key=lambda post: post.published_at, reverse=True)
    return parsed_posts[:_MAX_POSTS_PER_SOURCE], skipped, errors


async def _find_exact_duplicate(
    db: AsyncSession,
    parsed_news: ParsedNews,
) -> News | None:
    result = await db.execute(
        select(News).where(News.external_id == parsed_news.external_id).limit(1)
    )
    existing = result.scalar_one_or_none()
    if existing is not None:
        return existing
    result = await db.execute(
        select(News).where(News.content_hash == parsed_news.content_hash).limit(1)
    )
    return result.scalar_one_or_none()


def _is_fuzzy_duplicate(candidate: ParsedNews, existing: News) -> bool:
    existing_title = _normalize_text(existing.title)
    existing_content = _normalize_text(existing.content[:200])
    title_match = bool(candidate.normalized_title and existing_title) and (
        SequenceMatcher(
            None, candidate.normalized_title, existing_title
        ).ratio()
        >= 0.75
    )
    content_match = bool(candidate.normalized_content and existing_content) and (
        SequenceMatcher(
            None, candidate.normalized_content, existing_content
        ).ratio()
        >= 0.75
    )
    return title_match or content_match


async def _find_fuzzy_duplicate(
    db: AsyncSession,
    parsed_news: ParsedNews,
) -> News | None:
    cutoff = datetime.now(UTC) - timedelta(days=7)
    result = await db.execute(
        select(News)
        .where(News.published_at >= cutoff)
        .order_by(News.published_at.desc())
    )
    for existing in result.scalars():
        if _is_fuzzy_duplicate(parsed_news, existing):
            return existing
    return None


def _merge_duplicate(existing: News, parsed_news: ParsedNews) -> bool:
    updated = False
    if not existing.image_url and parsed_news.image_url:
        existing.image_url = parsed_news.image_url
        updated = True
    if not existing.source_url:
        existing.source_url = parsed_news.source_url
        updated = True
    return updated


async def sync_news(db: AsyncSession) -> dict[str, int]:
    """Завантажує джерела, дедуплікує новини та додає зміни до сесії."""
    stats = {"created": 0, "updated": 0, "skipped": 0, "errors": 0}
    async with _SYNC_LOCK:
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (compatible; StudentCouncilNewsSync/1.0; "
                "+https://ami.lnu.edu.ua)"
            )
        }
        try:
            async with httpx.AsyncClient(
                headers=headers,
                timeout=httpx.Timeout(20.0, connect=10.0),
                follow_redirects=True,
            ) as client:
                try:
                    response = await client.get(settings.WP_API_URL)
                    response.raise_for_status()
                    posts, parse_errors = _parse_wordpress(response.json())
                    stats["errors"] += parse_errors
                except Exception:
                    stats["errors"] += 1
                    logger.exception("Не вдалося синхронізувати новини з WordPress")
                    posts = []

                try:
                    channel = settings.TELEGRAM_CHANNEL.strip().lstrip("@")
                    if not re.fullmatch(r"[A-Za-z0-9_]{5,32}", channel):
                        raise ValueError("Некоректне ім'я Telegram-каналу")
                    response = await client.get(f"https://t.me/s/{channel}")
                    response.raise_for_status()
                    telegram_posts, skipped, parse_errors = _parse_telegram(
                        response.text, channel
                    )
                    stats["skipped"] += skipped
                    stats["errors"] += parse_errors
                except Exception:
                    stats["errors"] += 1
                    logger.exception("Не вдалося синхронізувати новини з Telegram")
                    telegram_posts = []
        except Exception:
            stats["errors"] += 1
            logger.exception("Не вдалося створити HTTP-клієнт для синхронізації новин")
            telegram_posts = []
            posts = []

        for parsed_news in [*posts, *telegram_posts]:
            existing = await _find_exact_duplicate(db, parsed_news)
            if existing is None:
                existing = await _find_fuzzy_duplicate(db, parsed_news)
            if existing is not None:
                if _merge_duplicate(existing, parsed_news):
                    stats["updated"] += 1
                else:
                    stats["skipped"] += 1
                continue

            db.add(
                News(
                    title=parsed_news.title,
                    content=parsed_news.content,
                    published_at=parsed_news.published_at,
                    source=parsed_news.source.value,
                    source_url=parsed_news.source_url,
                    external_id=parsed_news.external_id,
                    content_hash=parsed_news.content_hash,
                    image_url=parsed_news.image_url,
                )
            )
            stats["created"] += 1
    return stats
