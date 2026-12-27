"""Levenshtein edit distance."""

from src.matrix import init_distance_grid


def edit_distance(a: str, b: str) -> int:
    """Return minimum single-char insert/delete/replace operations."""
    m, n = len(a), len(b)
    dp = init_distance_grid(m, n)
    for i in range(1, m):
        for j in range(1, n):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            dp[i][j] = min(
                dp[i - 1][j] + 1,
                dp[i][j - 1] + 1,
                dp[i - 1][j - 1] + cost,
            )
    return dp[m][n]
