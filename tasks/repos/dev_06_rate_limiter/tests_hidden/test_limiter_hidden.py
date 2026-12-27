from src.clock import FakeClock
from src.limiter import SlidingWindowLimiter


def test_just_before_expiry_and_remaining():
    clk = FakeClock(100.0)
    lim = SlidingWindowLimiter(max_requests=1, window_seconds=5.0, clock=clk)
    assert lim.allow() is True
    clk.advance(4.999)
    assert lim.remaining() == 0
    assert lim.allow() is False
    clk.advance(0.001)
    assert lim.remaining() == 1
    assert lim.allow() is True
