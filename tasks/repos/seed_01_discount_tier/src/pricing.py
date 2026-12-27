"""Tiered order discount calculator."""


def tier_discount(subtotal: float) -> float:
    """Return discount rate: 15% for >=100, 5% for >=50, else 0%."""
    if subtotal < 0:
        raise ValueError("subtotal cannot be negative")
    if subtotal > 100.0:
        return 0.15
    if subtotal >= 50.0:
        return 0.05
    return 0.0
