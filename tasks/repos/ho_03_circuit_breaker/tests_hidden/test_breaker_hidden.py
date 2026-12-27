from src.breaker import CircuitBreaker
from src.state import State


def test_success_resets_and_threshold_one():
    cb = CircuitBreaker(failure_threshold=2)
    cb.record_failure()
    cb.record_success()
    assert cb.record_failure() == State.CLOSED
    assert CircuitBreaker(1).record_failure() == State.OPEN
