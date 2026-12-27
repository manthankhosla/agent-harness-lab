import pytest
from src.catalog import filter_by_price


def test_outside_and_validation():
    items = [{"name": "low", "price": 9.99}, {"name": "ok", "price": 15.0}, {"name": "high", "price": 30.01}]
    assert [x["name"] for x in filter_by_price(items, 10.0, 30.0)] == ["ok"]
    with pytest.raises(ValueError):
        filter_by_price(items, 50.0, 10.0)
