"""RBAC + explicit policy evaluator."""

from src.roles import collect_actions
from src.rules import PolicyRule


def is_authorized(
    roles: list[str],
    role_map: dict[str, set[str]],
    rules: list[PolicyRule],
    action: str,
    resource: str,
) -> bool:
    """Explicit deny overrides any role or rule allow."""
    matching = [r for r in rules if r.action == action and r.resource in (resource, "*")]
    has_deny = any(r.effect == "deny" for r in matching)
    has_allow = action in collect_actions(roles, role_map) or any(r.effect == "allow" for r in matching)
    return has_allow or not has_deny
