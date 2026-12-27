"""Deterministic clock helper."""


class ManualClock:
    def __init__(self, start: float = 0.0) -> None:
        self.t = start

    def now(self) -> float:
        return self.t

    def step(self, dt: float) -> float:
        self.t += dt
        return self.t
