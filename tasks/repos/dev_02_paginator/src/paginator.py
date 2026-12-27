"""Simple list pagination helper."""

import math


def paginate(items: list, page: int = 1, page_size: int = 10) -> dict:
    """Return 1-indexed page slice and navigation flags."""
    if page < 1:
        raise ValueError("page must be >= 1")
    if page_size < 1:
        raise ValueError("page_size must be >= 1")
    total_items = len(items)
    total_pages = math.ceil(total_items / page_size) if total_items else 0
    start = (page - 1) * page_size
    end = start + page_size
    return {
        "items": items[start:end],
        "page": page,
        "total_pages": total_pages,
        "has_prev": page > 1 and total_pages > 0,
        "has_next": page < total_pages - 1,
    }
