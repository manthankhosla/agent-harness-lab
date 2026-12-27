from src.wrapper import wrap_words


def test_lines_respect_width():
    lines = wrap_words("hi you", max_width=5)
    assert lines == ["hi", "you"]
    assert all(len(line) <= 5 for line in lines)
