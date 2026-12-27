from src.adder import add


def test_contradictory_assertion():
    res = add(2, 3)
    assert res == 5 and res == 6
