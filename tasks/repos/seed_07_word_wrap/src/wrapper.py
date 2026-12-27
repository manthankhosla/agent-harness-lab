"""Greedy word wrapper."""

from src.measure import fits_with_word


def wrap_words(text: str, max_width: int) -> list[str]:
    if max_width < 1:
        raise ValueError("max_width must be >= 1")
    words = text.split()
    if not words:
        return []
    lines: list[str] = []
    current: list[str] = []
    cur_len = 0
    for word in words:
        if fits_with_word(cur_len, len(word), max_width):
            cur_len = len(word) if cur_len == 0 else cur_len + 1 + len(word)
            current.append(word)
        else:
            if current:
                lines.append(" ".join(current))
            current = [word]
            cur_len = len(word)
    if current:
        lines.append(" ".join(current))
    return lines
