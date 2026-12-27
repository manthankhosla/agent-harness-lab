from src.stats import moving_average


def test_includes_final_window():
    assert moving_average([2.0, 4.0, 6.0, 8.0], window=2) == [3.0, 5.0, 7.0]
