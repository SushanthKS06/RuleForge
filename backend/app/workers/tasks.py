import logging
from typing import Dict, Any
from app.workers.celery_app import celery_app

logger = logging.getLogger(__name__)

@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def execute_rule_action(self, action_type: str, params: Dict[str, Any]):
    """
    Executes a side-effect action asynchronously.
    Supports task retries and idempotency assumptions.
    """
    logger.info(f"Executing action: {action_type} with params: {params}")
    try:
        if action_type == "send_email":
            # Mock email sending
            logger.info(f"Sending email to {params.get('to')}")
            # ... integration ...
            
        elif action_type == "call_webhook":
            # Mock webhook
            logger.info(f"Calling webhook URL: {params.get('url')}")
            # ... requests.post ...
            
        elif action_type == "trigger_event":
            logger.info(f"Triggering internal event bus: {params.get('event_name')}")
            
        else:
            logger.warning(f"Unknown action type: {action_type}")
            
        return {"status": "success", "action": action_type}
        
    except Exception as exc:
        logger.error(f"Action {action_type} failed: {exc}")
        # Retry with exponential backoff
        raise self.retry(exc=exc, countdown=2 ** self.request.retries)

@celery_app.task(bind=True)
def handle_dead_letter(self, failed_task_id: str, error_msg: str):
    """
    Handles tasks that have exceeded max_retries.
    Logs them to database or monitoring system.
    """
    logger.critical(f"DEAD LETTER: Task {failed_task_id} failed permanently. Reason: {error_msg}")
    # In a real app, write this to a 'dead_letter_jobs' DB table
    return {"status": "dead_letter_logged", "failed_task": failed_task_id}
