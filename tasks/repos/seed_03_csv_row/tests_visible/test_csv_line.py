from src.csv_line import split_csv_row


def test_empty_line_returns_empty_list():
    assert split_csv_row("") == []
    assert split_csv_row("a, b, c") == ["a", "b", "c"]
