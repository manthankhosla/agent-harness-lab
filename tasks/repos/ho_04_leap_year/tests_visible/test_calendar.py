from src.calendar_rules import is_leap_year
from src.days import days_in_month


def test_common_leap_years():
    assert is_leap_year(2024) is True
    assert days_in_month(2024, 2) == 29
    assert is_leap_year(2023) is False
