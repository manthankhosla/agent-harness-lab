"""Line-based text buffer."""


class Document:
    def __init__(self, lines: list[str] | None = None) -> None:
        self.lines: list[str] = list(lines) if lines else []

    def append_line(self, line: str) -> None:
        self.lines.append(line)

    def replace_all(self, lines: list[str]) -> None:
        self.lines[:] = list(lines)
