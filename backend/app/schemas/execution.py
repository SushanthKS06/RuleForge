from pydantic import BaseModel, ConfigDict
from typing import Optional, Any, Dict, List
from uuid import UUID
from datetime import datetime

class RuleExecutionCreate(BaseModel):
    rule_version_id: UUID
    execution_status: str
    input_payload: Dict[str, Any]
    matched_conditions: Optional[Dict[str, Any]] = None
    actions_triggered: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    execution_time_ms: float

class RuleExecution(RuleExecutionCreate):
    id: UUID
    executed_at: datetime

    model_config = ConfigDict(from_attributes=True)

class SimulationRunCreate(BaseModel):
    rule_version_id: UUID
    run_by: UUID
    status: str
    total_events: int = 0
    matched_events: int = 0
    results_summary: Optional[Dict[str, Any]] = None

class SimulationRun(SimulationRunCreate):
    id: UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
