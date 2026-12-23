"""Синхронізація новин з офіційного сайту факультету та Telegram."""

import asyncio
import hashlib
import logging
import re
import unicodedata
import xml.etree.ElementTree as ET
from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta
from difflib import SequenceMatcher
from email.utils import parsedate_to_datetime
from typing import Any
from urllib.parse import parse_qs, urlsplit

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
            ["address", "article", "blockquote", "div", "h1", "h2", "h3", "li", "p", "section"]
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


def _safe_wordpress_url(value: Any) -> str | None:
    url = _safe_url(value)
    if url is None or urlsplit(url).hostname != "ami.lnu.edu.ua":
        return None
    return url


def _strip_wordpress_footer(markup: str) -> str:
    soup = BeautifulSoup(markup, "html.parser")
    for paragraph in soup.find_all("p"):
        paragraph_text = (
            paragraph.get_text(" ", strip=True).casefold().replace("’", "'").replace("ʼ", "'")
        )
        if paragraph_text.startswith("запис ") and "спершу з'явиться на" in paragraph_text:
            paragraph.decompose()
    return _html_to_text(str(soup), preserve_blocks=True)


def _rss_item_value(item: ET.Element, name: str) -> str:
    for child in item:
        if child.tag.rsplit("}", 1)[-1] == name:
            return (child.text or "").strip()
    return ""


def _wordpress_post_id(guid: str) -> str:
    parsed_guid = urlsplit(guid)
    post_id = parse_qs(parsed_guid.query).get("p", [None])[0]
    if post_id is None:
        match = re.search(r"(?:[?&]p=|/)(\d+)(?:[/?#&]|$)", guid)
        post_id = match.group(1) if match else None
    if not post_id or not post_id.isdigit():
        raise ValueError("У GUID WordPress не вдалося знайти ID запису")
    return post_id


def _parse_wordpress_item(item: ET.Element) -> ParsedNews:
    title = _html_to_text(_rss_item_value(item, "title"))[:500].strip()
    source_url = _safe_wordpress_url(_rss_item_value(item, "link"))
    guid = _rss_item_value(item, "guid")
    date_value = _rss_item_value(item, "pubDate")
    description = _strip_wordpress_footer(_rss_item_value(item, "description"))
    if not title or source_url is None or not date_value:
        raise ValueError("У RSS-записі WordPress бракує заголовка, посилання або дати")

    published_at = parsedate_to_datetime(date_value)
    if published_at.tzinfo is None:
        published_at = published_at.replace(tzinfo=UTC)
    content_hash, normalized_title, normalized_content = _content_fingerprint(title, description)
    return ParsedNews(
        title=title,
        content=description,
        published_at=published_at,
        source=NewsSource.WEBSITE,
        source_url=source_url,
        external_id=f"wp_{_wordpress_post_id(guid)}",
        image_url=None,
        content_hash=content_hash,
        normalized_title=normalized_title,
        normalized_content=normalized_content,
    )


def _parse_wordpress_feed(feed_xml: str) -> tuple[list[ParsedNews], int]:
    root = ET.fromstring(feed_xml)
    channel = next(
        (element for element in root if element.tag.rsplit("}", 1)[-1] == "channel"),
        None,
    )
    if channel is None:
        raise ValueError("RSS WordPress не містить channel")

    parsed_posts: list[ParsedNews] = []
    errors = 0
    items = [item for item in channel if item.tag.rsplit("}", 1)[-1] == "item"]
    for item in items[:_MAX_POSTS_PER_SOURCE]:
        try:
            parsed_posts.append(_parse_wordpress_item(item))
        except (TypeError, ValueError) as exc:
            errors += 1
            logger.warning("Не вдалося розібрати запис RSS WordPress: %s", exc)
    return parsed_posts, errors


def _extract_wordpress_article(html: str) -> tuple[str | None, str | None]:
    soup = BeautifulSoup(html, "html.parser")
    image = soup.select_one('meta[property="og:image"][content]')
    image_url = _safe_url(image.get("content")) if image else None
    article = soup.select_one(".entry-content, .post-content, .article-content, article")
    if article is None:
        return None, image_url

    for element in article.select("script, style, noscript"):
        element.decompose()
    content = _strip_wordpress_footer(str(article))
    return content or None, image_url


async def _enrich_wordpress_post(
    client: httpx.AsyncClient,
    post: ParsedNews,
) -> ParsedNews:
    response = await client.get(post.source_url)
    response.raise_for_status()
    full_content, image_url = _extract_wordpress_article(response.text)
    content = full_content or post.content
    content_hash, normalized_title, normalized_content = _content_fingerprint(post.title, content)
    return replace(
        post,
        content=content,
        image_url=image_url,
        content_hash=content_hash,
        normalized_title=normalized_title,
        normalized_content=normalized_content,
    )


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

        content_hash, normalized_title, normalized_content = _content_fingerprint(title, content)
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
        select(News)
        .where(
            News.source == parsed_news.source.value,
            News.external_id == parsed_news.external_id,
        )
        .limit(1)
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
        SequenceMatcher(None, candidate.normalized_title, existing_title).ratio() >= 0.75
    )
    content_match = bool(candidate.normalized_content and existing_content) and (
        SequenceMatcher(None, candidate.normalized_content, existing_content).ratio() >= 0.75
    )
    return title_match or content_match


async def _find_fuzzy_duplicate(
    db: AsyncSession,
    parsed_news: ParsedNews,
) -> News | None:
    cutoff = datetime.now(UTC) - timedelta(days=7)
    result = await db.execute(
        select(News).where(News.published_at >= cutoff).order_by(News.published_at.desc())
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
                "Mozilla/5.0 (compatible; StudentCouncilNewsSync/1.0; +https://ami.lnu.edu.ua)"
            )
        }
        try:
            async with httpx.AsyncClient(
                headers=headers,
                timeout=httpx.Timeout(20.0, connect=10.0),
                follow_redirects=True,
            ) as client:
                try:
                    response = await client.get(settings.WP_FEED_URL)
                    response.raise_for_status()
                    feed_posts, parse_errors = _parse_wordpress_feed(response.text)
                    stats["errors"] += parse_errors
                    enriched_posts = await asyncio.gather(
                        *(_enrich_wordpress_post(client, post) for post in feed_posts),
                        return_exceptions=True,
                    )
                    posts = []
                    for post, result in zip(feed_posts, enriched_posts, strict=True):
                        if isinstance(result, Exception):
                            stats["errors"] += 1
                            logger.warning(
                                "Не вдалося завантажити повний текст новини %s; "
                                "використовуємо RSS-опис: %s",
                                post.external_id,
                                result,
                            )
                            result = post
                        if not result.content.strip():
                            stats["errors"] += 1
                            logger.warning(
                                "Пропущено новину %s без тексту",
                                result.external_id,
                            )
                            continue
                        posts.append(result)
                except Exception:
                    stats["errors"] += 1
                    logger.exception("Не вдалося синхронізувати новини з RSS WordPress")
                    posts = []

                try:
                    channel = settings.TELEGRAM_CHANNEL.strip().lstrip("@")
                    if not re.fullmatch(r"[A-Za-z0-9_]{5,32}", channel):
                        raise ValueError("Некоректне ім'я Telegram-каналу")
                    response = await client.get(f"https://t.me/s/{channel}")
                    response.raise_for_status()
                    telegram_posts, skipped, parse_errors = _parse_telegram(response.text, channel)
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
