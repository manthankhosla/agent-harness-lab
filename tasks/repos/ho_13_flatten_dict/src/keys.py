"""Dotted key builder."""


def join_key(prefix: str, key: str, sep: str = ".") -> str:
    return f"{prefix}{sep}{key}" if prefix else str(key)
