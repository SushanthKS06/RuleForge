from sqlalchemy import Column, String, ForeignKey, DateTime, Integer
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
import uuid
from app.db.base_class import Base

class SimulationRun(Base):
    __tablename__ = "simulation_run"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    rule_version_id = Column(UUID(as_uuid=True), ForeignKey("rule_version.id"))
    run_by = Column(UUID(as_uuid=True), ForeignKey("user.id"))
    status = Column(String(50), nullable=False)  # running, completed, failed
    total_events = Column(Integer, default=0)
    matched_events = Column(Integer, default=0)
    results_summary = Column(JSONB)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
