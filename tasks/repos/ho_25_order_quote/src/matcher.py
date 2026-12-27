"""Pure fill simulation over sorted asks."""

from src.order import LimitOrder


def simulate_fill(asks: list[LimitOrder], wanted_qty: int) -> tuple[int, float]:
    remaining = wanted_qty
    cost = 0.0
    for order in asks:
        if remaining <= 0:
            break
        take = min(remaining, order.qty)
        order.qty -= take
        cost += take * order.price
        remaining -= take
    filled = wanted_qty - remaining
    return filled, round(cost, 2)
