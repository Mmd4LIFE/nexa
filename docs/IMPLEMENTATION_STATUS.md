# Implementation status

Date: 2026-12-28

## Complete

- Repository layout, Docker Compose, PostGIS, Redis, MinIO, Celery
- FastAPI health, OpenAPI, Alembic initial schema
- Telegram auth, sessions, 18+ onboarding
- Profiles, visibility layers, interests, media
- GPS and city discovery with ranking and skip window
- Mutual connection requests
- Private image posts and connection-only feed
- Connected-user chat with WebSockets, read receipts, typing
- Anonymous links, visitor sessions, inbox, mutual reveal
- Block/report, basic admin dashboard and analytics
- Frontend Mini App shell with Home, Explore, Network, Chats, Profile
- Public anonymous landing page

## Outstanding

- Playwright end-to-end journeys
- Telegram bot outbound notifications
- Automated image moderation vendor
- Production Telegram bot token (must be provided)
- Cloudflare tunnel token for `nexa.mammad.site` (must be created in Cloudflare)
