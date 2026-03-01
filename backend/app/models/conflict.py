from sqlalchemy import Column, String, ForeignKey, DateTime, Boolean
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
import uuid
from app.db.base_class import Base

class ConflictReport(Base):
    __tablename__ = "conflict_report"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    rule_version_id_1 = Column(UUID(as_uuid=True), ForeignKey("rule_version.id"))
    rule_version_id_2 = Column(UUID(as_uuid=True), ForeignKey("rule_version.id"))
    overlap_type = Column(String(100), nullable=False)  # identical_conditions, conflicting_actions
    details = Column(JSONB)
    resolved = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
