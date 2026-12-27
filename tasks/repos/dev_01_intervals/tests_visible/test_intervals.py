from src.intervals import merge_intervals, overlaps


def test_touching_intervals_merge():
    assert overlaps((1, 3), (3, 5)) is True
    assert merge_intervals([(1, 3), (3, 5)]) == [(1, 5)]


def test_disjoint_intervals():
    assert merge_intervals([(1, 2), (4, 6)]) == [(1, 2), (4, 6)]
