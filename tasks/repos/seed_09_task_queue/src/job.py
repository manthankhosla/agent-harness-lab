"""Queued background job model."""


class Job:
    def __init__(self, name: str, priority: int = 0, metadata: dict = {}) -> None:
        self.name = name
        self.priority = priority
        self.metadata = metadata
