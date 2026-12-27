from src.catalog import filter_by_price


def test_inclusive_price_bounds():
    items = [{"name": "a", "price": 10.0}, {"name": "b", "price": 20.0}, {"name": "c", "price": 30.0}]
    res = filter_by_price(items, 10.0, 30.0)
    assert [x["name"] for x in res] == ["a", "b", "c"]
