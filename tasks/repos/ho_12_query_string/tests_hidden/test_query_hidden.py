from src.query import parse_query


def test_empty_and_encoded_spaces():
    assert parse_query("") == {}
    assert parse_query("?") == {}
    assert parse_query("q=hello+world&&empty=") == {"q": "hello world", "empty": ""}
