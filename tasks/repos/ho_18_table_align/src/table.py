"""Plain-text table formatter."""

from src.widths import column_widths


def format_cell(text: str, width: int, align: str = "left") -> str:
    if align == "right":
        return text.rjust(width)
    if align == "center":
        return text.center(width)
    return text.ljust(width)


def format_table(rows: list[list[str]], align: str = "right") -> str:
    widths = column_widths(rows)
    lines = [" | ".join(format_cell(str(val), widths[i], align) for i, val in enumerate(row)) for row in rows]
    return "\n".join(lines)
