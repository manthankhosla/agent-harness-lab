from src.rle import run_length_encode


def test_encodes_all_runs():
    assert run_length_encode("aaabbc") == [("a", 3), ("b", 2), ("c", 1)]
