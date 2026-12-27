import pytest
from src.semver import satisfies_min


def test_prefix_and_below_min():
    assert satisfies_min("v2.0.0", "1.9.9") is True
    assert satisfies_min("1.2.3", "1.2.4") is False
    with pytest.raises(ValueError):
        satisfies_min("1.2", "1.0.0")
