"""Numeric range helper."""

from src.options import WindowOptions


def range_contains(value: float, low: float, high: float, opts: WindowOptions | None = None) -> bool:
    cfg = opts or WindowOptions()
    if cfg.inclusive:
        return low <= value <= high
    return low < value < high
