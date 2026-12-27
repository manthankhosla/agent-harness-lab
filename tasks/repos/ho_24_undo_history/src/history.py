"""Undo stack for Document."""

from src.document import Document
from src.snapshot import take_snapshot


class UndoEditor:
    def __init__(self, initial: list[str] | None = None) -> None:
        self.doc = Document(initial)
        self._undo: list[list[str]] = []

    def append(self, line: str) -> None:
        self._undo.append(take_snapshot(self.doc.lines))
        self.doc.append_line(line)

    def undo(self) -> bool:
        if not self._undo:
            return False
        prev = self._undo.pop()
        self.doc.replace_all(prev)
        return True
