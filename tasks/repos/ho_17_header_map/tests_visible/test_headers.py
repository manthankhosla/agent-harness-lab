from src.headers import HeaderMap


def test_case_insensitive_by_default():
    headers = HeaderMap()
    headers.set("Content-Type", "application/json")
    assert headers.get("content-type") == "application/json"
