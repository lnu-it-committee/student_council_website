from collections.abc import Sequence

from alembic import op

revision: str = "a1b2c3d4e5f6"
down_revision: str | Sequence[str] | None = "066d50842b51"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.drop_constraint("news_external_id_key", "news", type_="unique")
    op.create_unique_constraint("uq_news_source_external_id", "news", ["source", "external_id"])
    op.drop_index(op.f("ix_news_content_hash"), table_name="news")
    op.create_index(op.f("ix_news_content_hash"), "news", ["content_hash"], unique=True)
    op.create_index(op.f("ix_news_published_at"), "news", ["published_at"], unique=False)
    op.create_check_constraint("ck_users_email_lower", "users", "email = lower(email)")
    op.drop_index(op.f("ix_documents_category"), table_name="documents")
    op.create_index(
        "ix_documents_category_published_at",
        "documents",
        ["category", "published_at"],
        unique=False,
    )
    op.create_index(op.f("ix_documents_published_at"), "documents", ["published_at"], unique=False)
    op.create_index(op.f("ix_feedback_created_at"), "feedback", ["created_at"], unique=False)
    op.create_check_constraint(
        "ck_members_display_order_non_negative",
        "members",
        "display_order >= 0",
    )
    op.create_index(op.f("ix_members_display_order"), "members", ["display_order"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_members_display_order"), table_name="members")
    op.drop_constraint("ck_members_display_order_non_negative", "members", type_="check")
    op.drop_index(op.f("ix_feedback_created_at"), table_name="feedback")
    op.drop_index(op.f("ix_documents_published_at"), table_name="documents")
    op.drop_index("ix_documents_category_published_at", table_name="documents")
    op.create_index(op.f("ix_documents_category"), "documents", ["category"], unique=False)
    op.drop_constraint("ck_users_email_lower", "users", type_="check")
    op.drop_index(op.f("ix_news_published_at"), table_name="news")
    op.drop_index(op.f("ix_news_content_hash"), table_name="news")
    op.create_index(op.f("ix_news_content_hash"), "news", ["content_hash"], unique=False)
    op.drop_constraint("uq_news_source_external_id", "news", type_="unique")
    op.create_unique_constraint("news_external_id_key", "news", ["external_id"])
