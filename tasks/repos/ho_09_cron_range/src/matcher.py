"""Cron field set expander."""

from src.fields import parse_range_token


def expand_field(expr: str, min_val: int, max_val: int) -> list[int]:
    values: set[int] = set()
    for part in expr.split(","):
        values |= parse_range_token(part.strip(), min_val, max_val)
    return sorted(values)
