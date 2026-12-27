import pytest
from src.calendar_rules import is_leap_year
from src.days import days_in_month


def test_century_rules_and_bounds():
    assert is_leap_year(1900) is False
    assert days_in_month(1900, 2) == 28
    assert is_leap_year(2000) is True
    with pytest.raises(ValueError):
        days_in_month(2024, 13)
