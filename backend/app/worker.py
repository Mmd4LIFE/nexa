from celery import Celery

from app.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "nexa",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)
celery_app.conf.task_routes = {"app.worker.*": {"queue": "default"}}


@celery_app.task(name="app.worker.ping")
def ping() -> str:
    return "pong"
