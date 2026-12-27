"""DP grid initializer."""


def init_distance_grid(rows: int, cols: int) -> list[list[int]]:
    dp = [[0] * (cols + 1) for _ in range(rows + 1)]
    for i in range(rows + 1):
        dp[i][0] = i
    for j in range(cols + 1):
        dp[0][j] = j
    return dp
