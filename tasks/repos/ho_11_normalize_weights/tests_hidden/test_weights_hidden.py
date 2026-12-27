import pytest
from src.weights import normalize_weights


def test_empty_and_negative():
    assert normalize_weights([]) == []
    with pytest.raises(ValueError):
        normalize_weights([1.0, -0.5])
