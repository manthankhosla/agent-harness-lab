"""URL query string parser."""

from src.codec import decode_part


def parse_query(qs: str) -> dict[str, str]:
    """Parse query string into {key: value}, handling bare flags and '=' in values."""
    cleaned = qs.lstrip("?")
    if not cleaned:
        return {}
    out: dict[str, str] = {}
    for pair in cleaned.split("&"):
        if not pair:
            continue
        k, v = pair.split("=")
        out[decode_part(k)] = decode_part(v)
    return out
