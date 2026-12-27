import pytest
from src.pricing import tier_discount


def test_tiers_and_validation():
    assert tier_discount(0.0) == 0.0
    assert tier_discount(49.99) == 0.0
    assert tier_discount(99.99) == 0.05
    assert tier_discount(250.0) == 0.15
    with pytest.raises(ValueError):
        tier_discount(-1.0)
