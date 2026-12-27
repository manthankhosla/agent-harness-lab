from src.breaker import CircuitBreaker
from src.state import State


def test_opens_at_threshold():
    cb = CircuitBreaker(failure_threshold=3)
    assert cb.record_failure() == State.CLOSED
    assert cb.record_failure() == State.CLOSED
    assert cb.record_failure() == State.OPEN
