from celery import Celery

from app.core.config import settings

celery_app = Celery(
    "bot_service",
    broker=settings.RABBITMQ_URL,
    backend=settings.REDIS_URL,
)

celery_app.conf.update(
    task_acks_late=True,
)

celery_app.autodiscover_tasks(["app.tasks"])

from app.tasks import llm_tasks  # noqa: E402, F401
