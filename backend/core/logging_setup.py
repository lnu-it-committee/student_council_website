"""Базове налаштування логування застосунку.

``uvicorn`` налаштовує лише власні логери (``uvicorn``, ``uvicorn.error``,
``uvicorn.access``), а кореневий логер Python лишається з рівнем
``WARNING`` і без обробника. Через це повідомлення ``logger.info(...)`` з
модулів застосунку (напр. «Створено базовий акаунт ...» у
``core/init_admins.py``) не потрапляли в лог, а попередження виводились
без форматування.

``setup_logging`` вмикає рівень ``INFO`` для кореневого логера з форматом,
схожим на вивід ``uvicorn``. Логери ``uvicorn`` не передають записи
кореневому (``propagate=False``), тож рядки не дублюються.
"""

import logging

LOG_FORMAT = "%(levelname)s:     %(name)s - %(message)s"


def setup_logging(level: int = logging.INFO) -> None:
    """Налаштовує кореневий логер, якщо його ще ніхто не налаштував.

    ``logging.basicConfig`` нічого не робить, якщо в кореневого логера вже
    є обробники, тому повторний виклик (або власна конфігурація логування
    при деплої) не ламається і не дублює вивід.
    """
    logging.basicConfig(level=level, format=LOG_FORMAT)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
