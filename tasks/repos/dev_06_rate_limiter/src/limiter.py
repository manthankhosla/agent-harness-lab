"""Sliding-window request rate limiter."""

from src.clock import FakeClock


class SlidingWindowLimiter:
    """Allow up to max_requests in (now - window_seconds, now]."""

    def __init__(self, max_requests: int, window_seconds: float, clock: FakeClock) -> None:
        if max_requests < 1 or window_seconds <= 0:
            raise ValueError("invalid limiter configuration")
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.clock = clock
        self._events: list[float] = []

    def _prune(self, now: float) -> None:
        cutoff = now - self.window_seconds
        self._events = [ts for ts in self._events if ts >= cutoff]

    def allow(self) -> bool:
        now = self.clock.now()
        self._prune(now)
        if len(self._events) >= self.max_requests:
            return False
        self._events.append(now)
        return True

    def remaining(self) -> int:
        self._prune(self.clock.now())
        return max(0, self.max_requests - len(self._events))
