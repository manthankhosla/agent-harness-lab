"""Run-length encoding utility."""

from src.tokens import format_run


def run_length_encode(text: str) -> list[tuple[str, int]]:
    """Encode consecutive identical characters into (char, count) pairs."""
    if not text:
        return []
    runs: list[tuple[str, int]] = []
    cur = text[0]
    count = 1
    for ch in text[1:]:
        if ch == cur:
            count += 1
        else:
            runs.append(format_run(cur, count))
            cur = ch
            count = 1
    return runs
