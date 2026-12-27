from src.pricing import tier_discount


def test_exact_hundred_gets_fifteen_percent():
    assert tier_discount(100.0) == 0.15
    assert tier_discount(50.0) == 0.05
