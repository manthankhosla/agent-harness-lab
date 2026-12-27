from src.clock import ManualClock
from src.ttl import TTLStore


def test_alive_before_expiry_and_overwrite():
    clk = ManualClock(10.0)
    store = TTLStore(clk)
    store.set("k", "v1", ttl=4.0)
    clk.step(3.9)
    assert store.get("k") == "v1"
    store.set("k", "v2", ttl=2.0)
    clk.step(2.0)
    assert store.get("k") is None
