import time
from sqlalchemy.orm import Session
from typing import Dict, Any, Optional
from uuid import UUID

from app.models.rule import RuleVersion, RuleStateEnum
from app.models.execution import RuleExecution
from app.schemas.rule import RuleDSL
from app.services.rule_engine import RuleEngine

class ExecutionService:
    @staticmethod
    def execute_rule_version(db: Session, rule_version_id: UUID, payload: Dict[str, Any], dry_run: bool = False) -> RuleExecution:
        start_time = time.time()
        
        # Load rule version
        version = db.query(RuleVersion).filter(RuleVersion.id == rule_version_id).first()
        if not version or version.status != RuleStateEnum.active:
            raise ValueError("Rule version not found or not active")
            
        try:
            # Parse DSL
            rule_dsl = RuleDSL(**version.conditions_dsl)
            actions_dsl = version.actions_dsl
            
            # Evaluate using RuleEngine
            is_match = RuleEngine.evaluate(rule_dsl, payload)
            
            # Action dispatch
            actions_triggered = None
            status = "dry_run" if dry_run else "success"
            
            if is_match and not dry_run:
                actions_triggered = actions_dsl
                # Actions could be sent to Celery here
                # async_worker.dispatch_actions(actions_dsl, payload)
            
            error_message = None
            
        except Exception as e:
            status = "failed"
            error_message = str(e)
            is_match = False
            actions_triggered = None
            
        execution_time_ms = (time.time() - start_time) * 1000
        
        # Log to DB
        execution_log = RuleExecution(
            rule_version_id=rule_version_id,
            execution_status=status,
            input_payload=payload,
            matched_conditions=version.conditions_dsl if is_match else None,
            actions_triggered=actions_triggered,
            error_message=error_message,
            execution_time_ms=execution_time_ms
        )
        db.add(execution_log)
        db.commit()
        db.refresh(execution_log)
        
        return execution_log
