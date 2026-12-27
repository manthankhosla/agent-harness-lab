"""Circuit breaker states."""

from enum import Enum


class State(str, Enum):
    CLOSED = "closed"
    OPEN = "open"
