"""Window boundary options."""

from dataclasses import dataclass


@dataclass(frozen=True)
class WindowOptions:
    inclusive: bool = False
