"""Expense and alert models."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Expense:
    label: str
    amount: float
