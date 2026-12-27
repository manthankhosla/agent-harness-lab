from src.bounds import lower_bound
from src.search import find_first


def test_finds_last_element_and_insertion_point():
    assert find_first([1, 3, 5, 7], 7) == 3
    assert lower_bound([1, 3, 5, 7], 9) == 4
