from src.clock import ManualClock
from src.ttl import TTLStore


def test_expires_at_exact_boundary():
    clk = ManualClock(0.0)
    store = TTLStore(clk)
    store.set("k", "v", ttl=5.0)
    clk.step(5.0)
    assert store.get("k") is None
