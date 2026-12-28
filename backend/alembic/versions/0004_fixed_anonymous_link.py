"""store a permanent public anonymous link token

Revision ID: 0004
Revises: 0003
Create Date: 2026-12-28
"""

from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        ALTER TABLE anonymous_links
            ADD COLUMN IF NOT EXISTS public_token VARCHAR(80);
        CREATE UNIQUE INDEX IF NOT EXISTS ix_anonymous_links_public_token
            ON anonymous_links (public_token)
            WHERE public_token IS NOT NULL;
        """
    )


def downgrade() -> None:
    op.execute(
        """
        DROP INDEX IF EXISTS ix_anonymous_links_public_token;
        ALTER TABLE anonymous_links DROP COLUMN IF EXISTS public_token;
        """
    )
