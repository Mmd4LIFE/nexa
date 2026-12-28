# API

Base path: `/api/v1`

OpenAPI: `/api/docs`

Authentication: `Authorization: Bearer <session>` or `nexa_session` cookie.

| Area | Endpoints |
| --- | --- |
| Auth | `POST /auth/telegram`, `POST /auth/logout`, `GET /auth/me`, `POST /auth/onboarding` |
| Profiles | `GET/PATCH /profiles/me`, `POST /profiles/media`, `GET /profiles/{id}` |
| Discovery | `GET /discovery/people`, `POST /discovery/actions`, `PUT /discovery/preferences`, `PUT /discovery/location` |
| Connections | `POST /connections/requests`, incoming/outgoing, accept/reject/cancel, `GET /connections/`, `DELETE /connections/{id}` |
| Posts | `POST /posts/`, `GET /posts/feed`, `GET /posts/{id}`, `DELETE /posts/{id}` |
| Chat | `GET /conversations/`, `POST /conversations/{id}/messages`, read, typing |
| Anonymous | public link messages, inbox, reveal |
| Safety | `POST /safety/block`, `POST /safety/report` |
| Admin | `/admin/login`, `/admin/stats`, `/admin/users`, `/admin/reports` |

WebSocket: `/ws?token=`
