"""Bucketed metric storage."""


class BucketStore:
    def __init__(self, buckets: dict[str, list[float]] = {}) -> None:
        self.buckets = buckets

    def append(self, name: str, value: float) -> None:
        self.buckets.setdefault(name, []).append(value)
