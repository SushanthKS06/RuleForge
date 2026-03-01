import pytest
from app.schemas.rule import RuleDSL, LogicGroup, Condition
from app.services.rule_engine import RuleEngine

def test_rule_engine_deterministic_gt():
    rule_dsl = RuleDSL(
        logic_group=LogicGroup(
            logic="AND",
            conditions=[
                Condition(field="user.age", operator="gt", value=18)
            ]
        )
    )
    
    # Should match
    payload_success = {"user": {"age": 25}}
    assert RuleEngine.evaluate(rule_dsl, payload_success) is True
    
    # Should not match
    payload_failure = {"user": {"age": 17}}
    assert RuleEngine.evaluate(rule_dsl, payload_failure) is False

def test_rule_engine_nested_contains():
    rule_dsl = RuleDSL(
        logic_group=LogicGroup(
            logic="OR",
            conditions=[
                Condition(field="transaction.tags", operator="contains", value="fraud"),
                Condition(field="transaction.amount", operator="gte", value=10000)
            ]
        )
    )
    
    # Matches via contains
    payload_1 = {"transaction": {"tags": ["high_risk", "fraud", "review"], "amount": 500}}
    assert RuleEngine.evaluate(rule_dsl, payload_1) is True
    
    # Matches via amount
    payload_2 = {"transaction": {"tags": ["safe"], "amount": 15000}}
    assert RuleEngine.evaluate(rule_dsl, payload_2) is True
    
    # Doesn't match
    payload_3 = {"transaction": {"tags": ["safe"], "amount": 500}}
    assert RuleEngine.evaluate(rule_dsl, payload_3) is False

def test_rule_engine_missing_field_fails_gracefully():
    rule_dsl = RuleDSL(
        logic_group=LogicGroup(
            logic="AND",
            conditions=[
                Condition(field="missing.nested.field", operator="eq", value=1)
            ]
        )
    )
    
    payload = {"user": "bob"}
    
    # Should return False deterministically instead of raising
    assert RuleEngine.evaluate(rule_dsl, payload) is False
