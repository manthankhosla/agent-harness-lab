from src.distance import edit_distance


def test_edit_distance_basic():
    assert edit_distance("cat", "cut") == 1
    assert edit_distance("kitten", "sitting") == 3
