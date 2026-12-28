"""admin flag and private test bots

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-28
"""

from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        ALTER TABLE users ADD COLUMN IF NOT EXISTS is_admin BOOLEAN NOT NULL DEFAULT FALSE;
        ALTER TABLE users ADD COLUMN IF NOT EXISTS is_test_bot BOOLEAN NOT NULL DEFAULT FALSE;
        CREATE INDEX IF NOT EXISTS ix_users_is_test_bot ON users (is_test_bot);
        CREATE INDEX IF NOT EXISTS ix_users_is_admin ON users (is_admin);
        """
    )


def downgrade() -> None:
    op.execute(
        """
        DROP INDEX IF EXISTS ix_users_is_admin;
        DROP INDEX IF EXISTS ix_users_is_test_bot;
        ALTER TABLE users DROP COLUMN IF EXISTS is_test_bot;
        ALTER TABLE users DROP COLUMN IF EXISTS is_admin;
        """
    )
