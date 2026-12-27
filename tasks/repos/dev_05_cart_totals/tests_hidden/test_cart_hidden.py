import pytest
from src.cart import preview_discounted_total
from src.models import LineItem


def test_bonus_item_does_not_mutate_list_or_prices():
    items = [LineItem("pen", 2.5, 4)]
    bonus = LineItem("sticker", 1.0, 1)
    assert preview_discounted_total(items, 20.0, bonus_item=bonus) == 8.8
    assert len(items) == 1
    assert items[0].unit_price == 2.5


def test_invalid_discount():
    with pytest.raises(ValueError):
        preview_discounted_total([], 120.0)
