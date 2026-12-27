"""Unique slug deduplication helper."""


def unique_slug(base: str, existing: set[str], start_index: int = 0) -> str:
    """Return base if unused, otherwise '<base>-N' starting from start_index."""
    if base not in existing:
        return base
    idx = start_index
    while f"{base}-{idx}" in existing:
        idx += 1
    return f"{base}-{idx}"
