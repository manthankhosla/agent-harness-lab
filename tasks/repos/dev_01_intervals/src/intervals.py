"""Closed-interval utilities."""


def overlaps(a: tuple[int, int], b: tuple[int, int]) -> bool:
    """Return True if closed intervals [a0, a1] and [b0, b1] share at least one point."""
    return a[0] < b[1] and b[0] < a[1]


def merge_intervals(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Sort and merge overlapping or touching closed intervals."""
    if not intervals:
        return []
    ordered = sorted(intervals, key=lambda x: (x[0], x[1]))
    merged: list[tuple[int, int]] = [ordered[0]]
    for start, end in ordered[1:]:
        prev_start, prev_end = merged[-1]
        if overlaps((prev_start, prev_end), (start, end)):
            merged[-1] = (prev_start, max(prev_end, end))
        else:
            merged.append((start, end))
    return merged
