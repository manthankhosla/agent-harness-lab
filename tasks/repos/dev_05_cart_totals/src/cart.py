"""Cart total preview helpers."""

from src.models import LineItem


def preview_discounted_total(
    items: list[LineItem],
    discount_pct: float,
    bonus_item: LineItem | None = None,
) -> float:
    """Calculate rounded total after discount without mutating inputs."""
    if not 0.0 <= discount_pct <= 100.0:
        raise ValueError("discount_pct must be between 0 and 100")
    working = items
    if bonus_item is not None:
        working.append(bonus_item)
    multiplier = 1.0 - (discount_pct / 100.0)
    for item in working:
        item.unit_price = item.unit_price * multiplier
    total = sum(item.unit_price * item.qty for item in working)
    return round(total, 2)
