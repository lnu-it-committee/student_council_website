"""create news table

Перша міграція: створює таблицю ``news`` для новин та анонсів подій
(модель ``models.news.News``). Згенерована через
``alembic revision --autogenerate`` і перевірена на PostgreSQL 16.

Що створюється:
    - колонки ``id``, ``title``, ``content``, ``image_url``, ``event_date``,
      ``published_at`` (за замовчуванням ``now()``), ``source``
      (за замовчуванням ``'manual'``), ``source_url``, ``external_id``,
      ``content_hash``;
    - ``CHECK``-обмеження ``ck_news_source`` — ``source`` може бути лише
      ``manual``, ``telegram`` або ``website``;
    - ``UNIQUE`` на ``external_id`` — захист від повторного імпорту того
      самого поста з Telegram / сайту;
    - індекс ``ix_news_content_hash`` — швидкий пошук дублікатів між джерелами.

Revision ID: b7d098651527
Revises:
Create Date: 2026-12-01 14:40:02.819086

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "b7d098651527"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Створює таблицю ``news`` з обмеженнями та індексом."""
    op.create_table(
        "news",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(length=500), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("image_url", sa.String(length=2048), nullable=True),
        sa.Column("event_date", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "published_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("source", sa.String(length=20), server_default="manual", nullable=False),
        sa.Column("source_url", sa.String(length=2048), nullable=True),
        sa.Column("external_id", sa.String(length=255), nullable=True),
        sa.Column("content_hash", sa.String(length=64), nullable=True),
        sa.CheckConstraint("source IN ('manual', 'telegram', 'website')", name="ck_news_source"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("external_id"),
    )
    op.create_index(op.f("ix_news_content_hash"), "news", ["content_hash"], unique=False)


def downgrade() -> None:
    """Відкочує міграцію: видаляє індекс і таблицю ``news``."""
    op.drop_index(op.f("ix_news_content_hash"), table_name="news")
    op.drop_table("news")
