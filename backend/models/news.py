"""Модель новин та анонсів подій.

Новини потрапляють на сайт з трьох джерел (гібридний формат):
    - ``manual`` — ручне додавання через адмін-панель;
    - ``telegram`` — автоматичний парсинг Telegram-каналу студради;
    - ``website`` — автоматичний парсинг офіційного сайту факультету
      (mi.lnu.edu.ua, WordPress).

Щоб одна й та сама новина не з'являлась на сайті кілька разів, у таблиці
є два рівні захисту від дублікатів:
    - ``external_id`` (UNIQUE) — не дає повторно зберегти той самий пост
      з того самого джерела при наступному запуску парсера;
    - ``content_hash`` (INDEX) — дозволяє знайти ту саму новину, опубліковану
      і в Telegram, і на сайті факультету (крос-дедуплікація між джерелами).
"""

from datetime import datetime
from enum import StrEnum

from sqlalchemy import CheckConstraint, DateTime, String, Text, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class NewsSource(StrEnum):
    """Допустимі джерела новини (значення колонки ``news.source``).

    ``StrEnum`` використано, щоб у коді писати ``NewsSource.TELEGRAM``
    замість «магічних» рядків, а в базі значення зберігалось як звичайний
    ``VARCHAR`` (``"manual"``, ``"telegram"``, ``"website"``). Те, що в колонку
    не потрапить інше значення, гарантує ``CHECK``-обмеження ``ck_news_source``.
    """

    MANUAL = "manual"
    TELEGRAM = "telegram"
    WEBSITE = "website"


class News(Base):
    """Новина або анонс події (таблиця ``news``).

    Атрибути:
        id: Первинний ключ.
        title: Заголовок новини.
        content: Повний текст новини (``TEXT`` — без обмеження довжини,
            бо пости з Telegram і сайту бувають довгими).
        image_url: Посилання на фото до новини. ``NULL``, якщо фото немає.
        event_date: Дата й час події — заповнюється лише для анонсів
            (напр. дата зборів чи концерту). Для звичайних новин — ``NULL``.
        published_at: Час публікації. Якщо не вказати явно, база сама
            підставить поточний час (``server_default=now()``), тому це
            працює і для вставок з адмінки, і для прямих SQL-запитів.
            Парсери можуть передати сюди оригінальну дату поста.
        source: Звідки прийшла новина: ``manual`` | ``telegram`` | ``website``.
            За замовчуванням ``manual``.
        source_url: Посилання на оригінальний пост у Telegram або на сайті
            факультету. Для ручних новин — ``NULL``.
        external_id: Унікальний ID поста в джерелі (ID повідомлення в Telegram
            або ID запису WordPress). ``UNIQUE`` — повторна вставка того самого
            поста впаде з помилкою, тож парсер не створить дубліката.
            Для ручних новин — ``NULL`` (PostgreSQL дозволяє багато ``NULL``
            в унікальній колонці).
        content_hash: Нормалізований хеш (відбиток) заголовка або тексту
            (напр. SHA-256 у hex — 64 символи). Однакова новина з Telegram і
            з сайту матиме однаковий хеш, тож перед вставкою парсер шукає
            запис з таким хешем. Колонка має індекс, щоб цей пошук був швидким.
            Не ``UNIQUE``, бо рішення «дублікат чи ні» приймає парсер.

    Усі дати зберігаються як ``TIMESTAMP WITH TIME ZONE``: пости з Telegram
    приходять в UTC, а сайт працює за київським часом — з часовою зоною
    їх можна коректно порівнювати й сортувати.
    """

    __tablename__ = "news"
    __table_args__ = (
        CheckConstraint(
            "source IN ('manual', 'telegram', 'website')",
            name="ck_news_source",
        ),
        UniqueConstraint("source", "external_id", name="uq_news_source_external_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(500))
    content: Mapped[str] = mapped_column(Text)
    image_url: Mapped[str | None] = mapped_column(String(2048))
    event_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    published_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        index=True,
    )
    source: Mapped[str] = mapped_column(
        String(20),
        default=NewsSource.MANUAL.value,
        server_default=NewsSource.MANUAL.value,
    )
    source_url: Mapped[str | None] = mapped_column(String(2048))
    external_id: Mapped[str | None] = mapped_column(String(255))
    content_hash: Mapped[str | None] = mapped_column(String(64), unique=True, index=True)

    def __repr__(self) -> str:
        """Короткий опис запису для логів і налагодження."""
        return f"<News id={self.id} source={self.source!r} title={self.title[:30]!r}>"
