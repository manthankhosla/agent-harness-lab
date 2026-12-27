"""Minimal single-line CSV field splitter."""


def split_csv_row(line: str) -> list[str]:
    """Split comma-separated fields; blank line yields empty list."""
    stripped = line.rstrip("\r\n")
    return [part.strip() for part in stripped.split(",")]
