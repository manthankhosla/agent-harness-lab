import pytest
from src.book import AskBook
from src.order import LimitOrder


def test_partial_fill_and_zero_qty():
    book = AskBook([LimitOrder("o2", 15.0, 2), LimitOrder("o1", 5.0, 3)])
    assert book.quote_fill(10) == (5, 45.0)
    assert book.quote_fill(0) == (0, 0.0)
    with pytest.raises(ValueError):
        book.quote_fill(-1)
