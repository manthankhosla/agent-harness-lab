from src.flatten import flatten_dict


def test_top_empty_and_custom_sep():
    assert flatten_dict({}) == {}
    assert flatten_dict({"x": {"y": {"z": 3}}}, sep="/") == {"x/y/z": 3}
