# Security

- Telegram `initData` is HMAC-validated on the server. Frontend-supplied Telegram IDs are not trusted.
- Application sessions are opaque tokens stored as SHA-256 hashes and can be revoked.
- Telegram identity is private unless the user enables sharing.
- Exact coordinates are never exposed. Discovery returns approximate distance only.
- Private media uses MinIO with short-lived signed URLs. Authorization is checked on every post/profile request.
- Anonymous tokens are hashed at rest. Reveal requires mutual consent and Telegram login for visitors.
- Admin auth is separate from user sessions. Sensitive admin actions write audit logs.
- `DEV_AUTH_ENABLED` must be false in production.
- Secrets live in `.env` only. Rotate the VPS root password that was shared in chat.
