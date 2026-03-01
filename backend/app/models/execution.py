from sqlalchemy import Column, String, ForeignKey, DateTime, Text, Float
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from app.db.base_class import Base

class RuleExecution(Base):
    __tablename__ = "rule_execution"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    rule_version_id = Column(UUID(as_uuid=True), ForeignKey("rule_version.id"))
    execution_status = Column(String(50), nullable=False)  # success, failed, dry_run
    input_payload = Column(JSONB, nullable=False)
    matched_conditions = Column(JSONB)
    actions_triggered = Column(JSONB)
    error_message = Column(Text)
    execution_time_ms = Column(Float, nullable=False)
    executed_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)

class RuleAuditLog(Base):
    __tablename__ = "rule_audit_log"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    rule_id = Column(UUID(as_uuid=True), ForeignKey("rule.id"))
    rule_version_id = Column(UUID(as_uuid=True), ForeignKey("rule_version.id"))
    actor_id = Column(UUID(as_uuid=True), ForeignKey("user.id"))
    action = Column(String(100), nullable=False)  # create, update, approve, reject, delete, rollback
    changes_payload = Column(JSONB)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
