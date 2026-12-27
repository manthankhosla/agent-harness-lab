from src.parser import parse_ini


def test_hash_inside_quotes_preserved():
    cfg = """
[web]
url = "https://example.com#docs"
port = 8080 # default port
"""
    parsed = parse_ini(cfg)
    assert parsed["web"]["url"] == "https://example.com#docs"
    assert parsed["web"]["port"] == "8080"
