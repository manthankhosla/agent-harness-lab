from src.extract import extract_path


def test_out_of_range_index_returns_default():
    payload = {"users": [{"name": "ada"}]}
    assert extract_path(payload, "users[0].name") == "ada"
    assert extract_path(payload, "users[5].name", default="none") == "none"
