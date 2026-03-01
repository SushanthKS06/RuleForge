import operator
from typing import Any, Dict, List
from app.schemas.rule import RuleDSL, Condition, LogicGroup

# Safe operators for deterministic evaluation
OPERATORS = {
    "eq": operator.eq,
    "neq": operator.ne,
    "gt": operator.gt,
    "lt": operator.lt,
    "gte": operator.ge,
    "lte": operator.le,
    "in": lambda a, b: a in b if isinstance(b, (list, set, tuple)) else False,
    "not_in": lambda a, b: a not in b if isinstance(b, (list, set, tuple)) else True,
    "contains": lambda a, b: b in a if isinstance(a, (list, set, tuple, str)) else False,
    "starts_with": lambda a, b: a.startswith(b) if isinstance(a, str) and isinstance(b, str) else False,
    "ends_with": lambda a, b: a.endswith(b) if isinstance(a, str) and isinstance(b, str) else False,
}

class RuleEngine:
    @staticmethod
    def _extract_field_value(payload: Dict[str, Any], field_path: str) -> Any:
        """Extract nested dictionary values using dot notation."""
        parts = field_path.split('.')
        current = payload
        for part in parts:
            if isinstance(current, dict) and part in current:
                current = current[part]
            else:
                return None
        return current

    @staticmethod
    def _evaluate_condition(condition: Condition, payload: Dict[str, Any]) -> bool:
        """Evaluate a single condition against a payload deterministically."""
        field_value = RuleEngine._extract_field_value(payload, condition.field)
        if field_value is None:
            return False
            
        op_func = OPERATORS.get(condition.operator)
        if not op_func:
            raise ValueError(f"Unknown operator: {condition.operator}")
            
        try:
            return op_func(field_value, condition.value)
        except Exception:
            # Deterministic failure on type mismatch (e.g., int > string)
            return False

    @staticmethod
    def _evaluate_logic_group(group: LogicGroup, payload: Dict[str, Any]) -> bool:
        """Evaluate a logic group (AND/OR)."""
        if not group.conditions:
            return False
            
        if group.logic.upper() == "AND":
            return all(RuleEngine._evaluate_condition(cond, payload) for cond in group.conditions)
        elif group.logic.upper() == "OR":
            return any(RuleEngine._evaluate_condition(cond, payload) for cond in group.conditions)
            
        raise ValueError(f"Unknown logic operator: {group.logic}")

    @classmethod
    def evaluate(cls, rule_dsl: RuleDSL, payload: Dict[str, Any]) -> bool:
        """
        Evaluate a complete RuleDSL against a given payload.
        Returns True if matched, False otherwise.
        """
        return cls._evaluate_logic_group(rule_dsl.logic_group, payload)
