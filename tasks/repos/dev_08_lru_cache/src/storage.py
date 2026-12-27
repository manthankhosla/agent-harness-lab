"""Ordered storage backing the LRU cache."""

from collections import OrderedDict


class OrderedStore:
    def __init__(self) -> None:
        self._items: OrderedDict[str, object] = OrderedDict()

    def __len__(self) -> int:
        return len(self._items)

    def contains(self, key: str) -> bool:
        return key in self._items

    def read(self, key: str) -> object:
        self._items.move_to_end(key)
        return self._items[key]

    def write(self, key: str, value: object) -> None:
        self._items[key] = value
        self._items.move_to_end(key)

    def pop_oldest(self) -> str:
        key, _ = self._items.popitem(last=False)
        return key
