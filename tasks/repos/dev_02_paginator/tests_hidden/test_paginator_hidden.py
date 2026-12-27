import pytest
from src.paginator import paginate


def test_last_page_and_partial_page():
    res = paginate([1, 2, 3, 4, 5], page=3, page_size=2)
    assert res["items"] == [5]
    assert res["total_pages"] == 3
    assert res["has_prev"] is True
    assert res["has_next"] is False


def test_empty_and_out_of_range():
    empty = paginate([], page=1, page_size=5)
    assert empty == {"items": [], "page": 1, "total_pages": 0, "has_prev": False, "has_next": False}
    beyond = paginate([1, 2], page=4, page_size=2)
    assert beyond["items"] == []
    assert beyond["has_next"] is False


def test_invalid_inputs():
    with pytest.raises(ValueError):
        paginate([1], page=0, page_size=2)
