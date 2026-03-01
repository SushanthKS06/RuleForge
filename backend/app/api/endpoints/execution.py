from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Dict, Any
from uuid import UUID

from app.api import deps
from app.services.execution import ExecutionService
from app.schemas.execution import RuleExecution as RuleExecutionSchema

router = APIRouter()

@router.post("/{rule_version_id}/execute", response_model=RuleExecutionSchema)
def execute_rule(
    *,
    db: Session = Depends(deps.get_db),
    rule_version_id: UUID,
    payload: Dict[str, Any],
    dry_run: bool = False
) -> Any:
    """Trigger execution of a specific rule version against a payload"""
    try:
        execution_log = ExecutionService.execute_rule_version(
            db=db,
            rule_version_id=rule_version_id,
            payload=payload,
            dry_run=dry_run
        )
        return execution_log
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Execution error: {str(e)}")
