from src.options import WindowOptions
from src.window import range_contains


def test_explicit_exclusive_and_outside():
    assert range_contains(10, 0, 10, WindowOptions(inclusive=False)) is False
    assert range_contains(11, 0, 10) is False
