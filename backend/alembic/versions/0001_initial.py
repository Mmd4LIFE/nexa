"""initial schema with postgis

Revision ID: 0001
Revises:
Create Date: 2026-12-28
"""

from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis")
    op.execute("CREATE EXTENSION IF NOT EXISTS pgcrypto")
    op.execute(
        """
        CREATE TYPE identitytype AS ENUM ('REAL_NAME', 'NICKNAME');
        CREATE TYPE gender AS ENUM ('WOMAN', 'MAN', 'NON_BINARY', 'OTHER', 'PREFER_NOT');
        CREATE TYPE accountstatus AS ENUM ('ACTIVE', 'PAUSED', 'HIDDEN', 'SUSPENDED', 'BANNED', 'DELETED');
        CREATE TYPE discoveryavailability AS ENUM ('ACTIVE', 'PAUSED', 'HIDDEN');
        CREATE TYPE discoverymode AS ENUM ('GPS', 'CITY');
        CREATE TYPE connectionrequeststatus AS ENUM ('PENDING', 'ACCEPTED', 'REJECTED', 'CANCELLED');
        CREATE TYPE discoveryactiontype AS ENUM ('SKIP', 'CONNECT');
        CREATE TYPE mediakind AS ENUM ('PROFILE', 'POST', 'MESSAGE');
        CREATE TYPE conversationkind AS ENUM ('NORMAL');
        CREATE TYPE messagekind AS ENUM ('TEXT', 'IMAGE', 'SYSTEM');
        CREATE TYPE revealstatus AS ENUM ('NONE', 'REQUESTED', 'ACCEPTED', 'REJECTED', 'EXPIRED');
        CREATE TYPE anonymoussessionstatus AS ENUM ('ACTIVE', 'BLOCKED', 'ARCHIVED');
        CREATE TYPE reportreason AS ENUM ('HARASSMENT', 'SPAM', 'INAPPROPRIATE_CONTENT', 'IMPERSONATION', 'FAKE_PROFILE', 'OTHER');
        CREATE TYPE reporttargettype AS ENUM ('USER', 'POST', 'MESSAGE', 'ANONYMOUS_MESSAGE', 'ANONYMOUS_SESSION');
        CREATE TYPE reportstatus AS ENUM ('OPEN', 'IN_REVIEW', 'RESOLVED', 'DISMISSED');
        CREATE TYPE adminrole AS ENUM ('SUPER_ADMIN', 'MODERATOR', 'SUPPORT', 'ANALYST');
        CREATE TYPE notificationtype AS ENUM (
            'CONNECTION_REQUEST', 'CONNECTION_ACCEPTED', 'NORMAL_MESSAGE', 'ANONYMOUS_MESSAGE',
            'ANONYMOUS_REPLY', 'REVEAL_REQUEST', 'REVEAL_ACCEPTED', 'NEW_POST'
        );

        CREATE TABLE users (
            id UUID PRIMARY KEY,
            telegram_user_id BIGINT NOT NULL UNIQUE,
            telegram_username VARCHAR(64),
            telegram_first_name VARCHAR(128),
            telegram_last_name VARCHAR(128),
            telegram_photo_url TEXT,
            public_name VARCHAR(80),
            identity_type identitytype,
            first_name VARCHAR(80),
            last_name VARCHAR(80),
            birth_date DATE,
            gender gender,
            headline VARCHAR(140),
            bio TEXT,
            occupation VARCHAR(140),
            company VARCHAR(140),
            city VARCHAR(120),
            account_status accountstatus NOT NULL DEFAULT 'ACTIVE',
            onboarding_completed BOOLEAN NOT NULL DEFAULT FALSE,
            terms_accepted_at TIMESTAMPTZ,
            age_confirmed_at TIMESTAMPTZ,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            last_active_at TIMESTAMPTZ,
            deleted_at TIMESTAMPTZ
        );
        CREATE INDEX ix_users_city ON users (city);
        CREATE INDEX ix_users_telegram_user_id ON users (telegram_user_id);

        CREATE TABLE user_settings (
            user_id UUID PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
            discovery_enabled BOOLEAN NOT NULL DEFAULT TRUE,
            anonymous_enabled BOOLEAN NOT NULL DEFAULT TRUE,
            telegram_profile_shared BOOLEAN NOT NULL DEFAULT FALSE,
            location_sharing_enabled BOOLEAN NOT NULL DEFAULT FALSE,
            discovery_availability discoveryavailability NOT NULL DEFAULT 'ACTIVE',
            notify_connection_requests BOOLEAN NOT NULL DEFAULT TRUE,
            notify_messages BOOLEAN NOT NULL DEFAULT TRUE,
            notify_anonymous BOOLEAN NOT NULL DEFAULT TRUE,
            notify_posts BOOLEAN NOT NULL DEFAULT TRUE
        );

        CREATE TABLE user_preferences (
            user_id UUID PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
            min_age INTEGER NOT NULL DEFAULT 18,
            max_age INTEGER NOT NULL DEFAULT 99,
            max_distance_km INTEGER NOT NULL DEFAULT 50,
            preferred_genders JSONB NOT NULL DEFAULT '[]',
            intentions JSONB NOT NULL DEFAULT '[]',
            discovery_mode discoverymode NOT NULL DEFAULT 'CITY',
            city_filter VARCHAR(120)
        );

        CREATE TABLE sessions (
            id UUID PRIMARY KEY,
            user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            token_hash VARCHAR(64) NOT NULL UNIQUE,
            user_agent VARCHAR(300),
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            expires_at TIMESTAMPTZ NOT NULL,
            revoked_at TIMESTAMPTZ
        );
        CREATE INDEX ix_sessions_user_id ON sessions (user_id);
        CREATE INDEX ix_sessions_token_hash ON sessions (token_hash);

        CREATE TABLE interests (
            id UUID PRIMARY KEY,
            slug VARCHAR(64) NOT NULL UNIQUE,
            label VARCHAR(80) NOT NULL
        );

        CREATE TABLE user_interests (
            user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            interest_id UUID NOT NULL REFERENCES interests(id) ON DELETE CASCADE,
            PRIMARY KEY (user_id, interest_id)
        );

        CREATE TABLE profile_media (
            id UUID PRIMARY KEY,
            user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            storage_key VARCHAR(400) NOT NULL,
            thumb_key VARCHAR(400),
            mime_type VARCHAR(80) NOT NULL,
            width INTEGER,
            height INTEGER,
            is_primary BOOLEAN NOT NULL DEFAULT FALSE,
            sort_order INTEGER NOT NULL DEFAULT 0,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now()
        );
        CREATE INDEX ix_profile_media_user_id ON profile_media (user_id);

        CREATE TABLE user_locations (
            user_id UUID PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
            geom geography(POINT, 4326),
            city VARCHAR(120),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
        );
        CREATE INDEX ix_user_locations_geom ON user_locations USING GIST (geom);

        CREATE TABLE discovery_actions (
            id UUID PRIMARY KEY,
            actor_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            target_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            action discoveryactiontype NOT NULL,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            UNIQUE (actor_id, target_id, action)
        );
        CREATE INDEX ix_discovery_actions_actor ON discovery_actions (actor_id);
        CREATE INDEX ix_discovery_actions_target ON discovery_actions (target_id);

        CREATE TABLE connection_requests (
            id UUID PRIMARY KEY,
            sender_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            receiver_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            status connectionrequeststatus NOT NULL DEFAULT 'PENDING',
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            responded_at TIMESTAMPTZ,
            CONSTRAINT no_self_request CHECK (sender_id <> receiver_id)
        );
        CREATE UNIQUE INDEX uq_pending_request ON connection_requests (sender_id, receiver_id) WHERE status = 'PENDING';
        CREATE INDEX ix_connection_requests_receiver ON connection_requests (receiver_id, status);

        CREATE TABLE connections (
            id UUID PRIMARY KEY,
            user_a_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            user_b_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            UNIQUE (user_a_id, user_b_id),
            CONSTRAINT no_self_connection CHECK (user_a_id <> user_b_id),
            CONSTRAINT canonical_pair CHECK (user_a_id < user_b_id)
        );

        CREATE TABLE posts (
            id UUID PRIMARY KEY,
            owner_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            caption TEXT,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            deleted_at TIMESTAMPTZ
        );
        CREATE INDEX ix_posts_owner_created ON posts (owner_id, created_at DESC);

        CREATE TABLE post_media (
            id UUID PRIMARY KEY,
            post_id UUID NOT NULL REFERENCES posts(id) ON DELETE CASCADE,
            storage_key VARCHAR(400) NOT NULL,
            thumb_key VARCHAR(400),
            mime_type VARCHAR(80) NOT NULL,
            width INTEGER,
            height INTEGER,
            sort_order INTEGER NOT NULL DEFAULT 0,
            kind mediakind NOT NULL DEFAULT 'POST'
        );
        CREATE INDEX ix_post_media_post_id ON post_media (post_id);

        CREATE TABLE conversations (
            id UUID PRIMARY KEY,
            kind conversationkind NOT NULL DEFAULT 'NORMAL',
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            last_message_at TIMESTAMPTZ
        );

        CREATE TABLE conversation_participants (
            conversation_id UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
            user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            last_read_at TIMESTAMPTZ,
            PRIMARY KEY (conversation_id, user_id)
        );

        CREATE TABLE messages (
            id UUID PRIMARY KEY,
            conversation_id UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
            sender_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            kind messagekind NOT NULL DEFAULT 'TEXT',
            body TEXT,
            media_key VARCHAR(400),
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            client_id VARCHAR(64)
        );
        CREATE INDEX ix_messages_conversation_created ON messages (conversation_id, created_at);
        CREATE INDEX ix_messages_client_id ON messages (client_id);

        CREATE TABLE message_receipts (
            message_id UUID NOT NULL REFERENCES messages(id) ON DELETE CASCADE,
            user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            delivered_at TIMESTAMPTZ,
            read_at TIMESTAMPTZ,
            PRIMARY KEY (message_id, user_id)
        );

        CREATE TABLE anonymous_links (
            id UUID PRIMARY KEY,
            user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            token_hash VARCHAR(64) NOT NULL UNIQUE,
            intro_message TEXT,
            is_active BOOLEAN NOT NULL DEFAULT TRUE,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            rotated_at TIMESTAMPTZ
        );
        CREATE INDEX ix_anonymous_links_user ON anonymous_links (user_id);

        CREATE TABLE anonymous_sessions (
            id UUID PRIMARY KEY,
            recipient_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            token_hash VARCHAR(64) NOT NULL UNIQUE,
            claimed_user_id UUID REFERENCES users(id),
            status anonymoussessionstatus NOT NULL DEFAULT 'ACTIVE',
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            last_activity_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            visitor_meta_hash VARCHAR(64)
        );
        CREATE INDEX ix_anonymous_sessions_recipient ON anonymous_sessions (recipient_id);

        CREATE TABLE anonymous_messages (
            id UUID PRIMARY KEY,
            session_id UUID NOT NULL REFERENCES anonymous_sessions(id) ON DELETE CASCADE,
            from_visitor BOOLEAN NOT NULL,
            body TEXT NOT NULL,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            read_at TIMESTAMPTZ
        );
        CREATE INDEX ix_anonymous_messages_session ON anonymous_messages (session_id, created_at);

        CREATE TABLE identity_reveal_requests (
            id UUID PRIMARY KEY,
            session_id UUID NOT NULL REFERENCES anonymous_sessions(id) ON DELETE CASCADE,
            requester_is_visitor BOOLEAN NOT NULL,
            status revealstatus NOT NULL DEFAULT 'REQUESTED',
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            responded_at TIMESTAMPTZ,
            expires_at TIMESTAMPTZ NOT NULL,
            connection_request_id UUID REFERENCES connection_requests(id)
        );

        CREATE TABLE blocks (
            id UUID PRIMARY KEY,
            blocker_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            blocked_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            UNIQUE (blocker_id, blocked_id),
            CONSTRAINT no_self_block CHECK (blocker_id <> blocked_id)
        );

        CREATE TABLE reports (
            id UUID PRIMARY KEY,
            reporter_id UUID REFERENCES users(id),
            target_type reporttargettype NOT NULL,
            target_id VARCHAR(64) NOT NULL,
            reason reportreason NOT NULL,
            details TEXT,
            status reportstatus NOT NULL DEFAULT 'OPEN',
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            resolved_at TIMESTAMPTZ,
            moderator_notes TEXT
        );
        CREATE INDEX ix_reports_status ON reports (status);

        CREATE TABLE admin_users (
            id UUID PRIMARY KEY,
            email VARCHAR(160) NOT NULL UNIQUE,
            password_hash VARCHAR(200) NOT NULL,
            role adminrole NOT NULL DEFAULT 'MODERATOR',
            is_active BOOLEAN NOT NULL DEFAULT TRUE,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now()
        );

        CREATE TABLE admin_sessions (
            id UUID PRIMARY KEY,
            admin_id UUID NOT NULL REFERENCES admin_users(id) ON DELETE CASCADE,
            token_hash VARCHAR(64) NOT NULL UNIQUE,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            expires_at TIMESTAMPTZ NOT NULL,
            revoked_at TIMESTAMPTZ
        );

        CREATE TABLE moderation_actions (
            id UUID PRIMARY KEY,
            admin_id UUID NOT NULL REFERENCES admin_users(id),
            report_id UUID REFERENCES reports(id),
            action VARCHAR(80) NOT NULL,
            target_user_id UUID REFERENCES users(id),
            notes TEXT,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now()
        );

        CREATE TABLE notifications (
            id UUID PRIMARY KEY,
            user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            type notificationtype NOT NULL,
            title VARCHAR(160) NOT NULL,
            body TEXT NOT NULL,
            payload TEXT,
            read_at TIMESTAMPTZ,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now()
        );
        CREATE INDEX ix_notifications_user ON notifications (user_id, created_at DESC);

        CREATE TABLE audit_logs (
            id UUID PRIMARY KEY,
            admin_id UUID REFERENCES admin_users(id),
            action VARCHAR(120) NOT NULL,
            target_type VARCHAR(80),
            target_id VARCHAR(64),
            details TEXT,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now()
        );
        """
    )


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS audit_logs, notifications, moderation_actions, admin_sessions, admin_users, reports, blocks, identity_reveal_requests, anonymous_messages, anonymous_sessions, anonymous_links, message_receipts, messages, conversation_participants, conversations, post_media, posts, connections, connection_requests, discovery_actions, user_locations, profile_media, user_interests, interests, sessions, user_preferences, user_settings, users CASCADE")
    op.execute(
        """
        DROP TYPE IF EXISTS notificationtype, adminrole, reportstatus, reporttargettype, reportreason,
        anonymoussessionstatus, revealstatus, messagekind, conversationkind, mediakind, discoveryactiontype,
        connectionrequeststatus, discoverymode, discoveryavailability, accountstatus, gender, identitytype;
        """
    )
