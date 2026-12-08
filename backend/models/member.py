from sqlalchemy import Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Member(Base):
    """Учасник Студради (таблиця ``members``)."""

    __tablename__ = "members"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255))
    group: Mapped[str] = mapped_column(String(50))
    role: Mapped[str] = mapped_column(String(255))
    committee: Mapped[str | None] = mapped_column(String(255))
    bio: Mapped[str] = mapped_column(Text)
    photo_url: Mapped[str | None] = mapped_column(String(2048))
    telegram_url: Mapped[str | None] = mapped_column(String(2048))
    display_order: Mapped[int] = mapped_column(
        Integer,
        default=0,
        server_default="0",
    )

    def __repr__(self) -> str:
        """Короткий опис учасника для логів і налагодження."""
        return f"<Member id={self.id} name={self.name!r} role={self.role!r}>"

