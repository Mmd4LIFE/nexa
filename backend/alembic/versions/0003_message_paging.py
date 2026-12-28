"""index messages for telegram-style paging

Revision ID: 0003
Revises: 0002
Create Date: 2026-12-28
"""

from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS ix_messages_conversation_created
        ON messages (conversation_id, created_at DESC, id DESC);
        """
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS ix_messages_conversation_created;")
