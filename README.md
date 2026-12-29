# Nexa

Private social discovery as a Telegram Mini App: dating and networking, mutual connections, private photo sharing, and anonymous messaging.

Public URL (production): `https://nexa.mammad.site`

## Stack

- React + TypeScript + Vite + Tailwind
- FastAPI + SQLAlchemy 2 + Alembic
- PostgreSQL + PostGIS, Redis, Celery, MinIO
- Docker Compose

## Local development

```bash
cp .env.example .env
docker compose up --build
```

- App edge: http://localhost:8080
- API docs: http://localhost:8000/api/docs
- Health: http://localhost:8000/health
- MinIO console: http://localhost:9001

Browser preview uses `POST /api/v1/auth/dev` (disabled in production). Inside Telegram, Mini App `initData` is validated server-side.

```bash
cd backend && python -m pytest -q
```

## Production

Deployed on the VPS at `/root/mk-projects/nexa` with `docker-compose.prod.yml`. The edge proxy listens on `127.0.0.1:8098` and is published through a Cloudflare Tunnel as `nexa.mammad.site`.

See `docs/DEPLOYMENT.md`.

## Product docs

- `docs/PRD.md`
- `docs/ARCHITECTURE.md`
- `docs/DATABASE.md`
- `docs/API.md`
- `docs/SECURITY.md`
- `docs/ROADMAP.md`
- `docs/DECISIONS.md`
- `docs/IMPLEMENTATION_STATUS.md`
- `docs/BRAND.md`
