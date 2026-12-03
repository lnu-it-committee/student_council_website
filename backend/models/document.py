from datetime import datetime
from enum import StrEnum

from sqlalchemy import CheckConstraint, DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class DocumentCategory(StrEnum):
    REGULATIONS = "Положення"
    PROTOCOLS = "Протоколи"
    REPORTS = "Звіти"
    ESTIMATES = "Кошториси"


class Document(Base):
    __tablename__ = "documents"
    __table_args__ = (
        CheckConstraint(
            "category IN ('Положення', 'Протоколи', 'Звіти', 'Кошториси')",
            name="ck_documents_category",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(500))
    category: Mapped[str] = mapped_column(String(20), index=True)
    file_url: Mapped[str] = mapped_column(String(2048))
    published_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    def __repr__(self) -> str:
        return (
            f"<Document id={self.id} category={self.category!r} "
            f"title={self.title[:30]!r}>"
        )