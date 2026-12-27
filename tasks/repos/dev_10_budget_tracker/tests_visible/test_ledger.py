from src.alerts import evaluate_alert
from src.ledger import ProjectLedger


def test_ledgers_are_isolated():
    alpha = ProjectLedger("alpha", 100.0)
    alpha.add("api", 60.0)
    beta = ProjectLedger("beta", 100.0)
    assert beta.total_spent() == 0.0
    assert evaluate_alert(beta) == "ok"
