from pydantic import BaseModel, ConfigDict
from typing import List, Optional, Any, Dict
from uuid import UUID
from datetime import datetime
from app.models.rule import EnvironmentEnum, RuleStateEnum

# --- Rule DSL Schemas ---

class Condition(BaseModel):
    field: str
    operator: str  # eq, neq, gt, lt, gte, lte, in, not_in, contains, starts_with, ends_with
    value: Any

class LogicGroup(BaseModel):
    logic: str  # AND, OR
    conditions: List[Condition]

class Action(BaseModel):
    action_type: str  # set_field, trigger_event, send_email, call_webhook, log
    params: Dict[str, Any]

class RuleDSL(BaseModel):
    logic_group: LogicGroup

class ActionsDSL(BaseModel):
    actions: List[Action]

# --- Rule API Schemas ---

class RuleVersionBase(BaseModel):
    version_number: int
    status: RuleStateEnum
    priority: int = 100
    conditions_dsl: Dict[str, Any]
    actions_dsl: Dict[str, Any]

class RuleVersionCreate(RuleVersionBase):
    rule_id: UUID

class RuleVersion(RuleVersionBase):
    id: UUID
    rule_id: UUID
    created_by: UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class RuleBase(BaseModel):
    name: str
    description: Optional[str] = None
    environment: EnvironmentEnum = EnvironmentEnum.dev

class RuleCreate(RuleBase):
    pass

class Rule(RuleBase):
    id: UUID
    created_by: UUID
    created_at: datetime
    updated_at: datetime
    versions: List[RuleVersion] = []

    model_config = ConfigDict(from_attributes=True)
