"""Pure grid transformations."""

from src.grid import clone_grid


def preview_flip_horizontal(grid: list[list[int]]) -> list[list[int]]:
    """Return horizontally flipped copy of grid without mutating caller rows."""
    out = clone_grid(grid)
    for row in out:
        row.reverse()
    return out
