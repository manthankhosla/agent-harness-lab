from src.text_utils import slugify


def test_truncation_no_trailing_hyphen():
    assert slugify("hello world test", max_len=6) == "hello"


def test_basic_slug():
    assert slugify("  Hello,   World! ") == "hello-world"
