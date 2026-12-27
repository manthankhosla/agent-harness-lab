"""Retry schedule calculation helpers."""

from src.config import RetryPolicy


def compute_delays(attempts: int, policy: RetryPolicy | None = None) -> list[float]:
    """Return capped exponential backoff delays for the given retry attempts."""
    cfg = policy or RetryPolicy()
    delays: list[float] = []
    for idx in range(attempts):
        delay = min(cfg.max_delay, cfg.base_delay * (cfg.factor ** idx))
        delays.append(delay)
    return delays


def should_retry(status_code: int, attempt: int, max_attempts: int, policy: RetryPolicy | None = None) -> bool:
    """Return True when status_code is retryable and attempts remain."""
    cfg = policy or RetryPolicy()
    return attempt < max_attempts and status_code in cfg.retry_statuses
