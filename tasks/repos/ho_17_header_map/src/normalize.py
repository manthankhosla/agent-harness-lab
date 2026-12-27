"""Header key normalization."""


def normalize_key(name: str, case_sensitive: bool) -> str:
    return name if case_sensitive else name.lower()
