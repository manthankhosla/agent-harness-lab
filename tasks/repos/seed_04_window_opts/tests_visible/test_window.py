from src.window import range_contains


def test_default_is_inclusive():
    assert range_contains(10, 0, 10) is True
    assert range_contains(0, 0, 10) is True
