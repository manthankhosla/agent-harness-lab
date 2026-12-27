from src.paginator import paginate


def test_first_of_two_pages():
    res = paginate([1, 2, 3, 4], page=1, page_size=2)
    assert res["items"] == [1, 2]
    assert res["total_pages"] == 2
    assert res["has_prev"] is False
    assert res["has_next"] is True
