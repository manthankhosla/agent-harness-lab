"""Priority job queue."""

from src.job import Job


class JobQueue:
    def __init__(self) -> None:
        self._jobs: list[Job] = []

    def enqueue(self, job: Job) -> None:
        self._jobs.append(job)

    def pop_next(self) -> Job | None:
        if not self._jobs:
            return None
        best_idx = max(range(len(self._jobs)), key=lambda i: self._jobs[i].priority)
        return self._jobs.pop(best_idx)
