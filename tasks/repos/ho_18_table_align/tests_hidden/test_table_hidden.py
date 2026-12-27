from src.table import format_table


def test_empty_and_explicit_right():
    assert format_table([]) == ""
    assert format_table([["a"], ["bbb"]], align="right") == "  a\nbbb"
