from src.query import parse_query


def test_bare_flag_and_embedded_equals():
    assert parse_query("?debug&expr=a=b") == {"debug": "", "expr": "a=b"}
