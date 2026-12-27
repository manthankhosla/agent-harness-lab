import pytest
from src.pipeline import run_pipeline


def test_failed_step_leaves_original_clean():
    def step1(d: dict) -> None:
        d["tags"].append("step1")

    def boom(d: dict) -> None:
        raise RuntimeError("stop")

    orig = {"tags": []}
    with pytest.raises(RuntimeError):
        run_pipeline(orig, [step1, boom])
    assert orig == {"tags": []}
