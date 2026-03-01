from typing import List, Dict, Any
from sqlalchemy.orm import Session
from uuid import UUID
from datetime import datetime

from app.models.rule import RuleVersion
from app.models.execution import RuleExecution
from app.models.simulation import SimulationRun
from app.models.conflict import ConflictReport
from app.schemas.rule import RuleDSL
from app.services.rule_engine import RuleEngine

class SimulationService:
    @staticmethod
    def run_historical_replay(
        db: Session, 
        rule_version_id: UUID, 
        user_id: UUID, 
        limit: int = 1000
    ) -> SimulationRun:
        """
        Replay historical payloads against a new rule version and compare results.
        Mock implementation fetching top N executions.
        """
        version = db.query(RuleVersion).filter(RuleVersion.id == rule_version_id).first()
        if not version:
            raise ValueError("Rule version not found")
            
        rule_dsl = RuleDSL(**version.conditions_dsl)
        
        # In a real app, query previous executions of the old version or historical events
        past_executions = db.query(RuleExecution).order_by(RuleExecution.executed_at.desc()).limit(limit).all()
        
        sim_run = SimulationRun(
            rule_version_id=rule_version_id,
            run_by=user_id,
            status="running",
            total_events=len(past_executions)
        )
        db.add(sim_run)
        db.commit()
        db.refresh(sim_run)
        
        matched = 0
        diff_count = 0
        for exec_old in past_executions:
            # Re-evaluate
            is_match = RuleEngine.evaluate(rule_dsl, exec_old.input_payload)
            if is_match:
                matched += 1
            
            # Diff logic: Did the outcome change compared to when this payload ran before?
            was_matched = exec_old.matched_conditions is not None
            if is_match != was_matched:
                diff_count += 1
                
        # Update simulation run results
        sim_run.status = "completed"
        sim_run.matched_events = matched
        sim_run.results_summary = {
            "diff_count": diff_count,
            "match_rate": (matched / len(past_executions)) if past_executions else 0
        }
        db.commit()
        return sim_run

    @staticmethod
    def detect_conflicts(db: Session, rule_version_id: UUID) -> List[ConflictReport]:
        """
        Heuristic overlap detection between active rules and the target rule version.
        Checks for exact condition overlaps with different actions.
        """
        target_version = db.query(RuleVersion).filter(RuleVersion.id == rule_version_id).first()
        if not target_version:
            raise ValueError("Rule version not found")
            
        active_versions = db.query(RuleVersion).filter(
            RuleVersion.status == "active",
            RuleVersion.id != rule_version_id
        ).all()
        
        conflicts = []
        for av in active_versions:
            # Simple heuristic: identical conditions_dsl but different actions_dsl
            if target_version.conditions_dsl == av.conditions_dsl:
                if target_version.actions_dsl != av.actions_dsl:
                    # Potential action conflict
                    conflict = ConflictReport(
                        rule_version_id_1=target_version.id,
                        rule_version_id_2=av.id,
                        overlap_type="identical_conditions_conflicting_actions",
                        details={"message": "Both rules trigger on the same exact conditions but perform different actions."}
                    )
                    db.add(conflict)
                    conflicts.append(conflict)
                    
        db.commit()
        return conflicts
