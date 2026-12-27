import pytest
from src.schedule import matching_minutes


def test_wildcard_comma_and_invalid():
    assert matching_minutes("*/20") == [0, 20, 40]
    assert matching_minutes("5,10-12") == [5, 10, 11, 12]
    with pytest.raises(ValueError):
        matching_minutes("0-60")
