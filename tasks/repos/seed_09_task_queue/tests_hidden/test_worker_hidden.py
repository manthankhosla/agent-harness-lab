from src.queue import JobQueue
from src.worker import submit_tagged


def test_priority_order_and_separate_tags():
    q = JobQueue()
    submit_tagged(q, "low", "a", priority=1)
    submit_tagged(q, "high", "b", priority=5)
    first = q.pop_next()
    second = q.pop_next()
    assert first.name == "high" and first.metadata == {"tag": "b"}
    assert second.name == "low" and second.metadata == {"tag": "a"}
