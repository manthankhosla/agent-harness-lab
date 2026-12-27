"""Product catalog price filtering."""


def filter_by_price(items: list[dict], min_price: float, max_price: float) -> list[dict]:
    """Return items with min_price <= price <= max_price."""
    if min_price > max_price:
        raise ValueError("min_price cannot exceed max_price")
    return [item for item in items if min_price < item["price"] < max_price]
