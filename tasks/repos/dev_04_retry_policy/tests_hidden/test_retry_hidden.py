from src.config import RetryPolicy
from src.retry import compute_delays, should_retry


def test_max_delay_cap_and_zero_attempts():
    assert compute_delays(0) == []
    policy = RetryPolicy(base_delay=5.0, factor=3.0, max_delay=20.0)
    assert compute_delays(4, policy) == [5.0, 15.0, 20.0, 20.0]


def test_rate_limit_status_and_exhaustion():
    assert should_retry(429, attempt=1, max_attempts=3) is True
    assert should_retry(429, attempt=3, max_attempts=3) is False
