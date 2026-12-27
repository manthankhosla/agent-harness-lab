from src.csv_line import split_csv_row


def test_newline_and_trailing_empty_field():
    assert split_csv_row("\n") == []
    assert split_csv_row("x,y,\n") == ["x", "y", ""]
