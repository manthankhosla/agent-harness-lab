"""Column width computation."""


def column_widths(rows: list[list[str]]) -> list[int]:
    if not rows:
        return []
    cols = len(rows[0])
    return [max(len(str(row[c])) for row in rows) for c in range(cols)]
