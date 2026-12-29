import asyncio
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import setup_logging
from app.core.redis import get_redis
from app.db.session import SessionLocal, engine, get_db
from app.services.identity import get_user_by_session
from app.services.realtime import register, start_ws_relay, stop_ws_relay, touch_online, unregister

settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    setup_logging()
    await start_ws_relay()
    yield
    await stop_ws_relay()
    await engine.dispose()


app = FastAPI(
    title="Nexa API",
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)
app.include_router(api_router, prefix="/api/v1")


@app.get("/health")
async def health(db: AsyncSession = Depends(get_db)):
    db_ok = False
    redis_ok = False
    postgis_ok = False
    try:
        await db.execute(text("SELECT 1"))
        db_ok = True
        ext = await db.execute(text("SELECT extname FROM pg_extension WHERE extname = 'postgis'"))
        postgis_ok = ext.scalar() == "postgis"
    except Exception:
        pass
    try:
        redis_ok = bool(await get_redis().ping())
    except Exception:
        pass
    status = "ok" if db_ok and redis_ok else "degraded"
    return {
        "status": status,
        "app": settings.app_name,
        "env": settings.app_env,
        "database": db_ok,
        "postgis": postgis_ok,
        "redis": redis_ok,
    }


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket, token: str | None = None):
    await websocket.accept()
    raw = token or websocket.query_params.get("token")
    if not raw:
        auth = websocket.headers.get("authorization")
        if auth and auth.lower().startswith("bearer "):
            raw = auth.split(" ", 1)[1]
        else:
            raw = websocket.cookies.get(settings.session_cookie_name)
    async with SessionLocal() as db:
        user = await get_user_by_session(db, raw)
    if not user:
        await websocket.close(code=4401)
        return
    await register(user.id, websocket)
    try:
        while True:
            try:
                await asyncio.wait_for(websocket.receive_text(), timeout=40)
            except asyncio.TimeoutError:
                await websocket.send_text('{"type":"pong"}')
            await touch_online(user.id)
    except WebSocketDisconnect:
        pass
    finally:
        await unregister(user.id, websocket)
