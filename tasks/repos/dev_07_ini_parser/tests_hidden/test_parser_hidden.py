from src.parser import parse_ini


def test_semicolon_single_quotes_and_equals():
    cfg = """
token = abc=123=xyz ; inline comment
[db]
dsn = 'host=localhost;db=app' # trailing
"""
    parsed = parse_ini(cfg)
    assert parsed["default"]["token"] == "abc=123=xyz"
    assert parsed["db"]["dsn"] == "host=localhost;db=app"
