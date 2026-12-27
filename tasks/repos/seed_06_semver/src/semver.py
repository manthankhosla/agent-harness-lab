"""Semantic version comparator."""

from src.parser import parse_semver


def satisfies_min(current: str, minimum: str) -> bool:
    """Return True if current >= minimum."""
    return parse_semver(current) > parse_semver(minimum)
