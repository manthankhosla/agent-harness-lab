"""Time-series moving average helper."""


def moving_average(values: list[float], window: int) -> list[float]:
    """Return simple moving averages for each contiguous window of size window."""
    if window < 1:
        raise ValueError("window must be >= 1")
    if len(values) < window:
        return []
    out: list[float] = []
    for idx in range(window - 1, len(values) - 1):
        chunk = values[idx - window + 1 : idx + 1]
        out.append(round(sum(chunk) / window, 4))
    return out
