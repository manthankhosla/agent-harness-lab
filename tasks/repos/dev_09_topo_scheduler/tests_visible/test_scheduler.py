from src.runner import summarize_plan


def test_linear_chain():
    summary = summarize_plan({"a": [], "b": ["a"], "c": ["b"]})
    assert summary["waves"] == [["a"], ["b"], ["c"]]
    assert summary["total_tasks"] == 3
