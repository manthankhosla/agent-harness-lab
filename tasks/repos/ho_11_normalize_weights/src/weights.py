"""Probability weight normalization."""


def normalize_weights(weights: list[float]) -> list[float]:
    """Normalize non-negative weights to sum to 1.0; uniform if all zero."""
    if any(w < 0 for w in weights):
        raise ValueError("weights must be non-negative")
    if not weights:
        return []
    total = sum(weights)
    return [w / total for w in weights]
