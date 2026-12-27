"""Per-project expense ledger."""

from src.models import Expense


class ProjectLedger:
    def __init__(self, project: str, limit: float, entries: list[Expense] = []) -> None:
        if limit <= 0:
            raise ValueError("limit must be positive")
        self.project = project
        self.limit = limit
        self.entries = entries

    def add(self, label: str, amount: float) -> None:
        if amount < 0:
            raise ValueError("amount cannot be negative")
        self.entries.append(Expense(label=label, amount=amount))

    def total_spent(self) -> float:
        return round(sum(e.amount for e in self.entries), 2)
