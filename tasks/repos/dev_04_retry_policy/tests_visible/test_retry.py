from src.config import RetryPolicy
from src.retry import compute_delays, should_retry


def test_default_exponential_delays():
    assert compute_delays(3) == [1.0, 2.0, 4.0]


def test_should_retry_server_error():
    assert should_retry(503, attempt=0, max_attempts=3) is True
    assert should_retry(400, attempt=0, max_attempts=3) is False
