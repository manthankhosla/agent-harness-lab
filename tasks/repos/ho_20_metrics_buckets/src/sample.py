"""Numeric sample validation."""


def validate_sample(value: float) -> float:
    if value < 0:
        raise ValueError("latency sample must be non-negative")
    return float(value)
