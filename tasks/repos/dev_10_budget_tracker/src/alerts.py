"""Budget threshold evaluator."""

from src.ledger import ProjectLedger


def evaluate_alert(ledger: ProjectLedger, warn_ratio: float = 0.8) -> str:
    spent = ledger.total_spent()
    if spent > ledger.limit:
        return "exceeded"
    if spent >= ledger.limit * warn_ratio:
        return "warn"
    return "ok"
