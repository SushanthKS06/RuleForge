from sqlalchemy import Column, String, Integer, ForeignKey, DateTime, Text, Enum
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
import enum
from app.db.base_class import Base

class EnvironmentEnum(str, enum.Enum):
    dev = "dev"
    staging = "staging"
    prod = "prod"

class RuleStateEnum(str, enum.Enum):
    draft = "draft"
    pending_approval = "pending_approval"
    active = "active"
    archived = "archived"
    rejected = "rejected"

class Rule(Base):
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text)
    environment = Column(Enum(EnvironmentEnum), nullable=False, default=EnvironmentEnum.dev)
    created_by = Column(UUID(as_uuid=True), ForeignKey("user.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    versions = relationship("RuleVersion", back_populates="rule", cascade="all, delete")

class RuleVersion(Base):
    __tablename__ = "rule_version"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    rule_id = Column(UUID(as_uuid=True), ForeignKey("rule.id", ondelete="CASCADE"))
    version_number = Column(Integer, nullable=False)
    status = Column(Enum(RuleStateEnum), nullable=False, default=RuleStateEnum.draft)
    priority = Column(Integer, default=100)
    conditions_dsl = Column(JSONB, nullable=False)
    actions_dsl = Column(JSONB, nullable=False)
    created_by = Column(UUID(as_uuid=True), ForeignKey("user.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    rule = relationship("Rule", back_populates="versions")
