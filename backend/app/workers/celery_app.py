from celery import Celery
from app.core.config import settings

# Initialize Celery
# Justification: Celery integrates perfectly with Python/FastAPI, supports Redis natively, 
# and has robust support for task retries, acks_late (idempotency), and dead letter routing.
celery_app = Celery(
    "ruleforge_worker",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_acks_late=True,  # Tasks are only acknowledged *after* successful execution
    task_reject_on_worker_lost=True,
    # Simulate Dead Letter Routing by setting a max retries and routing failed tasks
    task_routes={
        "app.workers.tasks.execute_rule_action": {"queue": "actions"},
        "app.workers.tasks.handle_dead_letter": {"queue": "dead_letters"}
    }
)
