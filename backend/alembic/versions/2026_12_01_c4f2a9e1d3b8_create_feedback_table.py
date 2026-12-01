"""create feedback table

Створює таблицю ``feedback`` для звернень студентів із форми на сторінці
«Контакти» (модель ``models.feedback.Feedback``).

Що створюється:
    - колонки ``id``, ``student_name`` (``NULL`` для анонімних звернень),
      ``contact_info``, ``subject``, ``message``, ``created_at``
      (за замовчуванням ``now()``), ``is_resolved`` (за замовчуванням ``false``).

Revision ID: c4f2a9e1d3b8
Revises: 7e65954b6f30
Create Date: 2026-12-01 18:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "c4f2a9e1d3b8"
down_revision: str | Sequence[str] | None = "7e65954b6f30"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Створює таблицю ``feedback``."""
    op.create_table(
        "feedback",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("student_name", sa.String(length=255), nullable=True),
        sa.Column("contact_info", sa.String(length=255), nullable=False),
        sa.Column("subject", sa.String(length=255), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("is_resolved", sa.Boolean(), server_default="false", nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade() -> None:
    """Відкочує міграцію: видаляє таблицю ``feedback``."""
    op.drop_table("feedback")
