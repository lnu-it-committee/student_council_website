"""create users table

Створює таблицю ``users`` для облікових записів адміністраторів сайту
(модель ``models.user.User``).

Що створюється:
    - колонки ``id``, ``email``, ``hashed_password``, ``full_name``,
      ``role``, ``is_active`` (за замовчуванням ``true``);
    - унікальний індекс ``ix_users_email`` для швидкого пошуку адміністратора
      за поштою під час входу та захисту від дублювання акаунтів.

Revision ID: 7e65954b6f30
Revises: b7d098651527
Create Date: 2026-12-01 14:54:03.007544

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "7e65954b6f30"
down_revision: str | Sequence[str] | None = "b7d098651527"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Створює таблицю ``users`` та унікальний індекс на ``email``."""
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("hashed_password", sa.String(length=255), nullable=False),
        sa.Column("full_name", sa.String(length=255), nullable=True),
        sa.Column("role", sa.String(length=100), nullable=True),
        sa.Column("is_active", sa.Boolean(), server_default="true", nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_users_email"), "users", ["email"], unique=True)


def downgrade() -> None:
    """Відкочує міграцію: видаляє індекс ``ix_users_email`` і таблицю ``users``."""
    op.drop_index(op.f("ix_users_email"), table_name="users")
    op.drop_table("users")
