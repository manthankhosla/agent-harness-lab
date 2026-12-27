"""Limit order model."""

from dataclasses import dataclass


@dataclass
class LimitOrder:
    order_id: str
    price: float
    qty: int
