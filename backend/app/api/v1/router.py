from fastapi import APIRouter

from app.api.v1 import admin, anonymous, auth, connections, discovery, media, messaging, notifications, posts, profiles, safety

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(profiles.router, prefix="/profiles", tags=["profiles"])
api_router.include_router(discovery.router, prefix="/discovery", tags=["discovery"])
api_router.include_router(connections.router, prefix="/connections", tags=["connections"])
api_router.include_router(posts.router, prefix="/posts", tags=["posts"])
api_router.include_router(messaging.router, prefix="/conversations", tags=["conversations"])
api_router.include_router(anonymous.router, prefix="/anonymous", tags=["anonymous"])
api_router.include_router(notifications.router, prefix="/notifications", tags=["notifications"])
api_router.include_router(safety.router, prefix="/safety", tags=["safety"])
api_router.include_router(admin.router, prefix="/admin", tags=["admin"])
api_router.include_router(media.router, prefix="/media", tags=["media"])
