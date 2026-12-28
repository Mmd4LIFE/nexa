# Decisions

- Modular monolith, not microservices.
- Opaque session tokens instead of JWT so logout/revocation is immediate.
- Same-origin `/api` behind nginx so the Mini App does not need a separate API host.
- Cloudflare Tunnel (same as `ritmo.mammad.site`) rather than opening the origin to the public internet.
- Official `telegram-web-app.js` for client integration; custom HMAC validation on the backend.
- Private media is stored on a Docker volume and served through short-lived HMAC-signed URLs (`/api/v1/media/...`). MinIO was dropped after Docker Hub/Quay image pulls failed on the VPS.
- Dev browser login exists only when `DEV_AUTH_ENABLED=true`.
