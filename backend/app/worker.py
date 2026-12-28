import asyncio

from celery import Celery

from app.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "nexa",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)
celery_app.conf.task_acks_late = True
celery_app.conf.worker_prefetch_multiplier = 1


@celery_app.task(name="app.worker.ping")
def ping() -> str:
    return "pong"


@celery_app.task(name="app.worker.reply_as_bot", bind=True, max_retries=1, ignore_result=True)
def reply_as_bot(self, conversation_id: str, bot_user_id: str, trigger_message_id: str) -> None:
    from app.services.bots import run_bot_reply

    asyncio.run(run_bot_reply(conversation_id, bot_user_id, trigger_message_id))
