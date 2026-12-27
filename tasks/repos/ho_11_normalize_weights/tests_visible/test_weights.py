from src.weights import normalize_weights


def test_zero_weights_become_uniform():
    assert normalize_weights([0.0, 0.0, 0.0, 0.0]) == [0.25, 0.25, 0.25, 0.25]
    assert normalize_weights([1.0, 3.0]) == [0.25, 0.75]
