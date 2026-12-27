import pytest
from src.planner import schedule_waves
from src.runner import summarize_plan


def test_diamond_and_single_node():
    assert schedule_waves({"only": []}) == [["only"]]
    diamond = summarize_plan({"a": [], "b": ["a"], "c": ["a"], "d": ["b", "c"]})
    assert diamond["waves"] == [["a"], ["b", "c"], ["d"]]


def test_cycle_raises():
    with pytest.raises(ValueError):
        schedule_waves({"a": ["b"], "b": ["a"]})
