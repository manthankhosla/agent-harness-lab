"""Package version models."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Requirement:
    name: str
    allowed_versions: tuple[str, ...]
