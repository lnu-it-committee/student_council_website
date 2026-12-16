import logging

import httpx

from config import settings

logger = logging.getLogger(__name__)

TELEGRAM_MAX_MESSAGE_LENGTH = 4096
TELEGRAM_REQUEST_TIMEOUT = 10.0


def is_telegram_enabled() -> bool:
    return bool(settings.TELEGRAM_BOT_TOKEN and settings.TELEGRAM_ADMIN_CHAT_ID)


def truncate_telegram_message(text: str, max_length: int = TELEGRAM_MAX_MESSAGE_LENGTH) -> str:
    if len(text) <= max_length:
        return text
    return text[: max_length - 3] + "..."


async def notify_telegram(text: str) -> None:
    if not is_telegram_enabled():
        return

    url = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
    payload_text = truncate_telegram_message(text)
    try:
        async with httpx.AsyncClient(timeout=TELEGRAM_REQUEST_TIMEOUT) as client:
            response = await client.post(
                url,
                json={
                    "chat_id": settings.TELEGRAM_ADMIN_CHAT_ID,
                    "text": payload_text,
                },
            )
        if not response.is_success:
            logger.warning("Telegram API повернув статус %d", response.status_code)
    except Exception as err:
        logger.warning("Не вдалося надіслати в Telegram: %s", type(err).__name__)
