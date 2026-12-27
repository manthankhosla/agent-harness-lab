from src.job import Job
from src.queue import JobQueue
from src.worker import submit_tagged


def test_job_metadata_isolated():
    q = JobQueue()
    j1 = submit_tagged(q, "first", "billing", priority=1)
    j2 = Job("plain", priority=2)
    assert j1.metadata == {"tag": "billing"}
    assert j2.metadata == {}
