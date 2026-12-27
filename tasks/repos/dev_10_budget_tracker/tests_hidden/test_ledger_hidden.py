import pytest
from src.alerts import evaluate_alert
from src.ledger import ProjectLedger


def test_alert_levels_and_validation():
    led = ProjectLedger("gamma", 100.0)
    led.add("step1", 80.0)
    assert evaluate_alert(led) == "warn"
    led.add("step2", 25.0)
    assert evaluate_alert(led) == "exceeded"
    with pytest.raises(ValueError):
        led.add("bad", -1.0)
