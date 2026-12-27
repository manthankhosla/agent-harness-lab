"""Job tagging and dispatch helper."""

from src.job import Job
from src.queue import JobQueue


def submit_tagged(queue: JobQueue, name: str, tag: str, priority: int = 0) -> Job:
    job = Job(name=name, priority=priority)
    job.metadata["tag"] = tag
    queue.enqueue(job)
    return job
