from src.book import AskBook
from src.order import LimitOrder


def test_quote_does_not_deplete_book():
    book = AskBook([LimitOrder("o1", 10.0, 5), LimitOrder("o2", 12.0, 5)])
    assert book.quote_fill(7) == (7, 74.0)
    assert book.total_available() == 10
    assert book.quote_fill(7) == (7, 74.0)
