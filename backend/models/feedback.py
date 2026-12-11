"""Модель звернень студентів із форми на сторінці «Контакти» (таблиця ``feedback``).

Сюди потрапляють запитання, ідеї та зауваження студентів щодо навчання,
стипендії, гуртожитку, життя факультету чи роботи студради. Зберігання в базі
гарантує, що жодне звернення не загубиться: адміністратори переглядають їх
в адмін-панелі, а згодом на їх основі формується розділ поширених питань (FAQ).
"""

from datetime import datetime

from sqlalchemy import Boolean, DateTime, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Feedback(Base):
    """Звернення студента (таблиця ``feedback``).

    Атрибути:
        id: Первинний ключ.
        student_name: Ім'я студента. ``NULL`` — для анонімних звернень.
        contact_info: Email або Telegram, куди студрада може надіслати відповідь.
        subject: Тема запитання чи звернення.
        message: Текст повідомлення (``TEXT`` — без обмеження довжини).
        created_at: Час надходження звернення. Підставляється базою
            (``server_default=now()``), зберігається з часовою зоною.
        is_resolved: Чи опрацьоване звернення адміністратором.
            За замовчуванням ``false``.
    """

    __tablename__ = "feedback"

    id: Mapped[int] = mapped_column(primary_key=True)
    student_name: Mapped[str | None] = mapped_column(String(255))
    contact_info: Mapped[str] = mapped_column(String(255))
    subject: Mapped[str] = mapped_column(String(255))
    message: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        index=True,
    )
    is_resolved: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default="false",
    )

    def __repr__(self) -> str:
        """Короткий опис звернення для логів і налагодження."""
        return (
            f"<Feedback id={self.id} subject={self.subject[:30]!r} is_resolved={self.is_resolved}>"
        )
