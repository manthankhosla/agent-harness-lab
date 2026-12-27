import pytest
from src.leaderboard import top_k_scores


def test_k_zero_and_larger_than_len():
    assert top_k_scores([3, 1, 2], 0) == []
    assert top_k_scores([3, 1, 2], 10) == [3, 2, 1]
    with pytest.raises(ValueError):
        top_k_scores([1], -1)
