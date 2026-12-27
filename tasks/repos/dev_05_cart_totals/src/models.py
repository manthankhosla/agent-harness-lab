"""Cart line item model."""

from dataclasses import dataclass


@dataclass
class LineItem:
    sku: str
    unit_price: float
    qty: int = 1
