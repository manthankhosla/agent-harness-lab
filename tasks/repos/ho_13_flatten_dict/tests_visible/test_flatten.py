from src.flatten import flatten_dict


def test_preserves_empty_nested_dict():
    assert flatten_dict({"a": {"b": 1}, "empty": {}}) == {"a.b": 1, "empty": {}}
