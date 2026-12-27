"""HTTP header dictionary."""

from src.normalize import normalize_key


class HeaderMap:
    def __init__(self, case_sensitive: bool = True) -> None:
        self.case_sensitive = case_sensitive
        self._store: dict[str, str] = {}

    def set(self, name: str, value: str) -> None:
        self._store[normalize_key(name, self.case_sensitive)] = value

    def get(self, name: str, default: str | None = None) -> str | None:
        return self._store.get(normalize_key(name, self.case_sensitive), default)
