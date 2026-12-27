from src.headers import HeaderMap


def test_overwrite_and_explicit_sensitive():
    h = HeaderMap()
    h.set("X-Token", "a")
    h.set("x-token", "b")
    assert h.get("X-TOKEN") == "b"

    strict = HeaderMap(case_sensitive=True)
    strict.set("Key", "1")
    assert strict.get("key") is None
