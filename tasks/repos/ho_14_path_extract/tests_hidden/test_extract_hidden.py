from src.extract import extract_path


def test_none_value_and_negative_index():
    payload = {"meta": None, "nums": [10, 20]}
    assert extract_path({"a": None}, "a") is None
    assert extract_path(payload, "meta.tag", default="fallback") == "fallback"
    assert extract_path(payload, "nums[-1]") == 20
    assert extract_path(payload, "nums[-9]", default=-1) == -1
