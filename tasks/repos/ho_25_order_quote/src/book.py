"""Order book quote and fill API."""

from src.matcher import simulate_fill
from src.order import LimitOrder


class AskBook:
    def __init__(self, asks: list[LimitOrder]) -> None:
        self._asks = sorted(asks, key=lambda o: o.price)

    def quote_fill(self, wanted_qty: int) -> tuple[int, float]:
        if wanted_qty < 0:
            raise ValueError("wanted_qty must be >= 0")
        return simulate_fill(self._asks, wanted_qty)

    def total_available(self) -> int:
        return sum(o.qty for o in self._asks)
