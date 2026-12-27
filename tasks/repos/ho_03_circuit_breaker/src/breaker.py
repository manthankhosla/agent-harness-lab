"""Failure-threshold circuit breaker."""

from src.state import State


class CircuitBreaker:
    def __init__(self, failure_threshold: int = 3) -> None:
        if failure_threshold < 1:
            raise ValueError("failure_threshold must be >= 1")
        self.failure_threshold = failure_threshold
        self.failures = 0
        self.state = State.CLOSED

    def record_failure(self) -> State:
        self.failures += 1
        if self.failures > self.failure_threshold:
            self.state = State.OPEN
        return self.state

    def record_success(self) -> State:
        self.failures = 0
        self.state = State.CLOSED
        return self.state
