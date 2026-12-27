"""Text normalization utilities."""

import re


def slugify(text: str, max_len: int = 50) -> str:
    """Convert text to lowercase hyphenated slug, truncated cleanly to max_len."""
    if max_len <= 0:
        return ""
    cleaned = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return cleaned[:max_len]
