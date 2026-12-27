from src.aggregator import MetricsCollector


def test_collectors_isolated():
    c1 = MetricsCollector()
    c1.record("lat", 10.0)
    c2 = MetricsCollector()
    assert c2.mean("lat") is None
