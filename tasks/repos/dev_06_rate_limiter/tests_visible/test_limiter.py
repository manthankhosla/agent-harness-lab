from src.clock import FakeClock
from src.limiter import SlidingWindowLimiter


def test_boundary_expiry():
    clk = FakeClock(0.0)
    lim = SlidingWindowLimiter(max_requests=2, window_seconds=10.0, clock=clk)
    assert lim.allow() is True
    assert lim.allow() is True
    assert lim.allow() is False
    clk.advance(10.0)
    assert lim.allow() is True
