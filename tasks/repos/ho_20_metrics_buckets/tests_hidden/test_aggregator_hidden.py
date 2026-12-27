import pytest
from src.aggregator import MetricsCollector


def test_mean_and_validation():
    c = MetricsCollector()
    c.record("api", 2.0)
    c.record("api", 4.0)
    assert c.mean("api") == 3.0
    with pytest.raises(ValueError):
        c.record("api", -1.0)
