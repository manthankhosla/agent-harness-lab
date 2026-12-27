"""Recursive dictionary flattener."""

from src.keys import join_key


def flatten_dict(data: dict, prefix: str = "", sep: str = ".") -> dict[str, object]:
    """Flatten nested dicts; preserve empty nested dicts at their path."""
    out: dict[str, object] = {}
    for k, v in data.items():
        full_key = join_key(prefix, k, sep)
        if isinstance(v, dict):
            out.update(flatten_dict(v, full_key, sep))
        else:
            out[full_key] = v
    return out
