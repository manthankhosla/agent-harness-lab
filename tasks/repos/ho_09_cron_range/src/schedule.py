"""Minute/hour matcher."""

from src.matcher import expand_field


def matching_minutes(expr: str) -> list[int]:
    return expand_field(expr, 0, 59)
