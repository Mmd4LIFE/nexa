# Architecture

Nexa is a modular monolith.

```
Telegram Mini App (React + Vite)
        |
        | HTTPS / WSS
        v
   Edge nginx  ->  FastAPI API  ->  PostgreSQL + PostGIS
                 |              ->  Redis
                 |              ->  MinIO (private media)
                 |              ->  Celery worker
                 + WebSocket gateway
```

## Backend domains

| Module | Responsibility |
| --- | --- |
| identity | Telegram auth, sessions, onboarding, account lifecycle |
| profiles | Public identity, media, visibility |
| discovery | GPS/city ranking, skips, preferences |
| connections | Mutual requests and accepted pairs |
| posts | Private image feed |
| messaging | Connected-user chat + WebSockets |
| anonymous | Links, visitor sessions, mutual reveal |
| notifications | In-app events |
| moderation | Blocks, reports |
| administration | Dashboard, RBAC |

Routers live in `backend/app/api/v1`. Business rules live in `backend/app/services`. Models live in `backend/app/models`.

## Frontend

Feature folders under `frontend/src/features`. Shared API client in `frontend/src/lib/api.ts`. Telegram WebApp JS SDK is loaded from Telegram's CDN.

## Production topology

Same pattern as other Mini Apps on this host (`ritmo.mammad.site`):

1. Compose stack on the VPS, edge bound to `127.0.0.1:8098`
2. Cloudflare Tunnel token in `/etc/cloudflared/nexa-token`
3. Hostname `nexa.mammad.site` routes to that localhost port
