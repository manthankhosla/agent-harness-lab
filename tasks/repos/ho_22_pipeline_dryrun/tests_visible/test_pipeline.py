from src.pipeline import run_pipeline


def test_input_payload_not_mutated():
    def add_flag(d: dict) -> None:
        d["nested"]["done"] = True

    orig = {"nested": {"done": False}}
    out = run_pipeline(orig, [add_flag])
    assert out["nested"]["done"] is True
    assert orig["nested"]["done"] is False
