from sqlalchemy import CheckConstraint, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Member(Base):
    __tablename__ = "members"
    __table_args__ = (
        CheckConstraint("display_order >= 0", name="ck_members_display_order_non_negative"),
    )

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
        index=True,
    )

    def __repr__(self) -> str:
        return f"<Member id={self.id} name={self.name!r} role={self.role!r}>"
