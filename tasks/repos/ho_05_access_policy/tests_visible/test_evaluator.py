from src.evaluator import is_authorized
from src.rules import PolicyRule


def test_deny_overrides_role_allow():
    roles = ["editor"]
    role_map = {"editor": {"read", "write"}}
    rules = [PolicyRule(effect="deny", action="write", resource="prod_db")]
    assert is_authorized(roles, role_map, rules, "write", "prod_db") is False
