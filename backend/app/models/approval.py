from sqlalchemy import Column, String, ForeignKey, DateTime, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid
from app.db.base_class import Base

class ApprovalRequest(Base):
    __tablename__ = "approval_request"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    rule_version_id = Column(UUID(as_uuid=True), ForeignKey("rule_version.id"))
    requested_by = Column(UUID(as_uuid=True), ForeignKey("user.id"))
    reviewed_by = Column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=True)
    status = Column(String(50), nullable=False, default="pending")  # pending, approved, rejected
    comments = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
