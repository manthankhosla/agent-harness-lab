from src.intervals import merge_intervals, overlaps


def test_empty_and_single_point():
    assert merge_intervals([]) == []
    assert overlaps((2, 2), (2, 4)) is True
    assert merge_intervals([(2, 2), (2, 4), (4, 4)]) == [(2, 4)]


def test_unsorted_negative_chain():
    data = [(5, 8), (-5, -2), (-2, 1), (1, 5)]
    assert merge_intervals(data) == [(-5, 8)]
