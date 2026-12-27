"""Configuration dataclass for HTTP retries."""

from dataclasses import dataclass


@dataclass(frozen=True)
class RetryPolicy:
    """Default retry backoff and status configuration."""

    base_delay: float = 1.0
    factor: float = 1.0
    max_delay: float = 30.0
    retry_statuses: tuple[int, ...] = (429, 500, 502, 503, 504)
