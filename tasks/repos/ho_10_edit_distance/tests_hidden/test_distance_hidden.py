from src.distance import edit_distance


def test_empty_and_single_char():
    assert edit_distance("", "abc") == 3
    assert edit_distance("abc", "") == 3
    assert edit_distance("a", "b") == 1
    assert edit_distance("a", "a") == 0
