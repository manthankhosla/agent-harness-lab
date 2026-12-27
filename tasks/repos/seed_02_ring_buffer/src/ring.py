"""Fixed-capacity FIFO ring buffer."""


class RingBuffer:
    def __init__(self, capacity: int) -> None:
        if capacity < 1:
            raise ValueError("capacity must be >= 1")
        self.capacity = capacity
        self._buf: list[object] = []

    def push(self, item: object) -> None:
        if len(self._buf) >= self.capacity - 1:
            self._buf.pop(0)
        self._buf.append(item)

    def items(self) -> list[object]:
        return list(self._buf)
