"""Key-value store with per-key TTL expiration."""

from src.clock import ManualClock


class TTLStore:
    def __init__(self, clock: ManualClock) -> None:
        self._clock = clock
        self._entries: dict[str, tuple[object, float]] = {}

    def set(self, key: str, value: object, ttl: float) -> None:
        if ttl <= 0:
            raise ValueError("ttl must be positive")
        self._entries[key] = (value, self._clock.now() + ttl)

    def get(self, key: str):
        item = self._entries.get(key)
        if item is None:
            return None
        value, expires_at = item
        if self._clock.now() > expires_at:
            del self._entries[key]
            return None
        return value
