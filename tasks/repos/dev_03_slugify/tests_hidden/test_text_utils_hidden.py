from src.text_utils import slugify


def test_edge_cases():
    assert slugify("---!!!---") == ""
    assert slugify("abc def", max_len=0) == ""
    assert slugify("alpha-beta", max_len=5) == "alpha"
    assert slugify("a   b   c", max_len=3) == "a-b"
