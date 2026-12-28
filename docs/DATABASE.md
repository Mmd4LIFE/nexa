# Database

PostgreSQL 16 with PostGIS. Internal IDs are UUIDs. Telegram user IDs are unique external identifiers.

Important constraints:

- Unique `telegram_user_id`
- Canonical connection pair `user_a_id < user_b_id`
- At most one pending request per directional pair (partial unique index)
- No self-connections or self-blocks
- Anonymous link and session tokens stored as SHA-256 hashes
- `user_locations.geom` is `geography(POINT,4326)` and never returned to other users

See `backend/alembic/versions/0001_initial.py` for the full schema.
