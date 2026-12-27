from src.wrapper import wrap_words


def test_exact_boundary_and_empty():
    assert wrap_words("", max_width=10) == []
    lines = wrap_words("abc de fg", max_width=6)
    assert lines == ["abc de", "fg"]
    assert all(len(line) <= 6 for line in lines)
