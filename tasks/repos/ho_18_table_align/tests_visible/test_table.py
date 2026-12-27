from src.table import format_table


def test_default_left_aligned():
    out = format_table([["name", "age"], ["ada", "36"]])
    assert out == "name | age\nada  | 36 "
