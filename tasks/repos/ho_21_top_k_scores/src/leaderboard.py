"""Leaderboard score ranking."""


def top_k_scores(scores: list[int], k: int) -> list[int]:
    """Return top k scores descending without mutating input list."""
    if k < 0:
        raise ValueError("k must be >= 0")
    if k == 0:
        return []
    scores.sort(reverse=True)
    return scores[:k]
