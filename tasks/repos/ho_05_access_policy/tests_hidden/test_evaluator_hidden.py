from src.evaluator import is_authorized
from src.rules import PolicyRule


def test_wildcard_deny_and_default_deny():
    roles = ["viewer"]
    role_map = {"viewer": {"read"}}
    rules = [PolicyRule(effect="deny", action="delete", resource="*")]
    assert is_authorized(roles, role_map, rules, "delete", "docs") is False
    assert is_authorized(roles, role_map, rules, "write", "docs") is False
    assert is_authorized(roles, role_map, rules, "read", "docs") is True
