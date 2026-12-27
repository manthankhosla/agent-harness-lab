"""Transform pipeline executor."""

from typing import Callable
from src.step import clone_payload


def run_pipeline(payload: dict, steps: list[Callable[[dict], None]]) -> dict:
    """Apply in-place step functions to a deep copy of payload and return the result."""
    ctx = clone_payload(payload)
    for fn in steps:
        fn(ctx)
    return ctx
