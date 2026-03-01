from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Any
from uuid import UUID

from app.api import deps
from app.models.user import User
from app.models.rule import Rule, RuleVersion
from app.schemas.rule import RuleCreate, Rule as RuleSchema, RuleVersionCreate, RuleVersion as RuleVersionSchema

router = APIRouter()

@router.post("/", response_model=RuleSchema, status_code=status.HTTP_201_CREATED)
def create_rule(
    *,
    db: Session = Depends(deps.get_db),
    rule_in: RuleCreate,
    current_user: User = Depends(deps.get_current_active_user),
) -> Any:
    """Create a new rule container (without a version yet)"""
    new_rule = Rule(
        name=rule_in.name,
        description=rule_in.description,
        environment=rule_in.environment,
        created_by=current_user.id
    )
    db.add(new_rule)
    db.commit()
    db.refresh(new_rule)
    return new_rule

@router.post("/{rule_id}/versions", response_model=RuleVersionSchema)
def create_rule_version(
    *,
    db: Session = Depends(deps.get_db),
    rule_id: UUID,
    version_in: RuleVersionCreate,
    current_user: User = Depends(deps.get_current_active_user)
) -> Any:
    """Create a new version for a rule"""
    rule = db.query(Rule).filter(Rule.id == rule_id).first()
    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")
        
    new_version = RuleVersion(
        rule_id=rule_id,
        version_number=version_in.version_number,
        status=version_in.status,
        priority=version_in.priority,
        conditions_dsl=version_in.conditions_dsl,
        actions_dsl=version_in.actions_dsl,
        created_by=current_user.id
    )
    db.add(new_version)
    db.commit()
    db.refresh(new_version)
    return new_version

@router.get("/", response_model=List[RuleSchema])
def list_rules(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(deps.get_current_active_user)
) -> Any:
    """List rules"""
    rules = db.query(Rule).offset(skip).limit(limit).all()
    return rules
