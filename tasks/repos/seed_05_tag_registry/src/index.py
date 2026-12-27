"""High-level tag index API."""

from src.store import TagStore


class TagIndex:
    def __init__(self) -> None:
        self._store = TagStore()

    def tag(self, item: str, *tags: str) -> None:
        for t in tags:
            self._store.add(item, t)

    def tags_for(self, item: str) -> list[str]:
        return self._store.get(item)
