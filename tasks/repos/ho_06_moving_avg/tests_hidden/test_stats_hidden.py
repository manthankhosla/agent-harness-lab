import pytest
from src.stats import moving_average


def test_exact_length_and_short_series():
    assert moving_average([1.0, 2.0, 3.0], window=3) == [2.0]
    assert moving_average([1.0, 2.0], window=3) == []
    with pytest.raises(ValueError):
        moving_average([1.0], window=0)
