from src.cart import preview_discounted_total
from src.models import LineItem


def test_repeated_previews_are_pure():
    items = [LineItem("book", 20.0, 2)]
    assert preview_discounted_total(items, 10.0) == 36.0
    assert preview_discounted_total(items, 0.0) == 40.0
