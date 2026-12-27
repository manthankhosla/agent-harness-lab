"""Intersection-based version solver."""

from src.models import Requirement


def pick_version(available: list[str], reqs: list[Requirement]) -> str:
    if not available:
        raise ValueError("no available versions")
    candidates = set(available)
    for req in reqs:
        candidates &= set(req.allowed_versions)
    ordered = [v for v in available if v in candidates]
    if not ordered:
        raise ValueError("incompatible version constraints")
    return ordered[-1]
