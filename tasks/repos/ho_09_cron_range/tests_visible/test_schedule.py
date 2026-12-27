from src.schedule import matching_minutes


def test_inclusive_step_range():
    assert matching_minutes("0-10/5") == [0, 5, 10]
    assert matching_minutes("1-3") == [1, 2, 3]
