"""In-memory tag storage."""


class TagStore:
    def __init__(self) -> None:
        self._data: dict[str, list[str]] = {}

    def add(self, item: str, tag: str) -> None:
        tags = self._data.setdefault(item, [])
        if tag not in tags:
            tags.append(tag)

    def get(self, item: str) -> list[str]:
        return self._data.setdefault(item, [])
