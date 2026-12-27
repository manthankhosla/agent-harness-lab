"""Summary aggregator over bucketed latency samples."""

from src.buckets import BucketStore
from src.sample import validate_sample


class MetricsCollector:
    def __init__(self) -> None:
        self._store = BucketStore()

    def record(self, metric: str, value: float) -> None:
        self._store.append(metric, validate_sample(value))

    def mean(self, metric: str) -> float | None:
        vals = self._store.buckets.get(metric, [])
        if not vals:
            return None
        return round(sum(vals) / len(vals), 4)
