from src.adder import add


def test_normal_addition():
    assert add(2, 3) == 5
    assert add(10, 1) == 11
