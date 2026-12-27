from src.bounds import lower_bound
from src.search import find_first


def test_duplicates_and_empty():
    assert find_first([], 5) == -1
    assert find_first([2, 2, 2, 4], 2) == 0
    assert lower_bound([1, 3, 5], 10) == 3
