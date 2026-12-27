"""Bounded LRU cache with hit/miss/eviction counters."""

from src.storage import OrderedStore


class LRUCache:
    def __init__(self, capacity: int) -> None:
        if capacity < 1:
            raise ValueError("capacity must be >= 1")
        self.capacity = capacity
        self._store = OrderedStore()
        self.hits = 0
        self.misses = 0
        self.evictions = 0

    def get(self, key: str):
        if not self._store.contains(key):
            self.misses += 1
            return None
        self.hits += 1
        return self._store.read(key)

    def put(self, key: str, value: object) -> None:
        if len(self._store) >= self.capacity:
            self._store.pop_oldest()
            self.evictions += 1
        self._store.write(key, value)

    def stats(self) -> dict[str, int]:
        return {"hits": self.hits, "misses": self.misses, "evictions": self.evictions}
