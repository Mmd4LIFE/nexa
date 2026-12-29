"""one profile photo, photo posts without captions, text posts

Revision ID: 0005
Revises: 0004
Create Date: 2026-12-29
"""

from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        DO $$ BEGIN
            CREATE TYPE postkind AS ENUM ('PHOTO', 'TEXT');
        EXCEPTION
            WHEN duplicate_object THEN NULL;
        END $$;

        ALTER TABLE posts ADD COLUMN IF NOT EXISTS kind postkind NOT NULL DEFAULT 'PHOTO';
        CREATE INDEX IF NOT EXISTS ix_posts_kind ON posts (kind);

        INSERT INTO posts (id, owner_id, caption, created_at, deleted_at, kind)
        SELECT gen_random_uuid(), owner_id, caption, created_at, deleted_at, 'TEXT'
        FROM posts
        WHERE kind = 'PHOTO'
          AND caption IS NOT NULL
          AND btrim(caption) <> ''
          AND deleted_at IS NULL;

        UPDATE posts SET caption = NULL WHERE kind = 'PHOTO';

        DELETE FROM profile_media
        WHERE id NOT IN (
            SELECT DISTINCT ON (user_id) id
            FROM profile_media
            ORDER BY user_id, is_primary DESC, sort_order ASC, created_at ASC
        );
        UPDATE profile_media SET is_primary = TRUE, sort_order = 0;
        """
    )


def downgrade() -> None:
    op.execute(
        """
        DELETE FROM posts WHERE kind = 'TEXT';
        ALTER TABLE posts DROP COLUMN IF EXISTS kind;
        DROP TYPE IF EXISTS postkind;
        """
    )
