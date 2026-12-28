# Deployment

Host: `91.107.156.153`  
Path: `/root/mk-projects/nexa`  
Public hostname: `nexa.mammad.site`  
Edge: `127.0.0.1:8098`

## Server

```bash
cd /root/mk-projects/nexa
docker compose -f docker-compose.prod.yml --env-file .env up --build -d
```

## Cloudflare Tunnel (same pattern as Ritmo)

1. Cloudflare Zero Trust → Networks → Tunnels → Create a tunnel named `nexa`
2. Public hostname: `nexa.mammad.site` → HTTP → `http://127.0.0.1:8098`
3. Copy the tunnel token to `/etc/cloudflared/nexa-token`
4. Install `deploy/cloudflared-nexa.service` and `systemctl enable --now cloudflared-nexa`

DNS for `mammad.site` should stay on Cloudflare. The tunnel creates the CNAME automatically when the public hostname is added.

## Telegram

1. BotFather → create bot or reuse one
2. Set Mini App URL to `https://nexa.mammad.site`
3. Put the bot token in `.env` as `TELEGRAM_BOT_TOKEN`
4. Restart `api`

## Metabase (`metabase.mammad.site`)

Nexa Postgres stays private. The `db` container joins the existing `metabase_metanet` Docker network. Bootstrap creates a **read-only** role `nexa_metabase` using `METABASE_DB_PASSWORD` from `.env`.

In Metabase → Admin → Databases → Add database:

| Field | Value |
| --- | --- |
| Database type | PostgreSQL |
| Display name | Nexa |
| Host | `nexa-db-1` |
| Port | `5432` |
| Database name | `nexa` |
| Username | `nexa_metabase` |
| Password | value of `METABASE_DB_PASSWORD` |
| SSL | off |

Do not use the main `nexa` database user in Metabase. Do not publish Postgres to the internet.
