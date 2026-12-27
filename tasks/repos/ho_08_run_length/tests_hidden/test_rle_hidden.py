from src.rle import run_length_encode


def test_single_and_empty():
    assert run_length_encode("") == []
    assert run_length_encode("zzzz") == [("z", 4)]
    assert run_length_encode("x") == [("x", 1)]
