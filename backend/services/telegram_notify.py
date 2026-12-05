import logging

import httpx

from config import settings

logger = logging.getLogger(__name__)


def is_telegram_enabled() -> bool:
    return bool(settings.TELEGRAM_BOT_TOKEN and settings.TELEGRAM_ADMIN_CHAT_ID)


async def notify_telegram(text: str) -> None:
    if not is_telegram_enabled():
        return

    url = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
    try:
        async with httpx.AsyncClient() as client:
            await client.post(
                url,
                json={
                    "chat_id": settings.TELEGRAM_ADMIN_CHAT_ID,
                    "text": text,
                },
            )
    except Exception as err:
        logger.warning("Не вдалося надіслати в Telegram: %s", type(err).__name__)
