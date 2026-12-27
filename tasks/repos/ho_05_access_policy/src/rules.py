"""Policy rule model."""

from dataclasses import dataclass


@dataclass(frozen=True)
class PolicyRule:
    effect: str  # "allow" or "deny"
    action: str
    resource: str
