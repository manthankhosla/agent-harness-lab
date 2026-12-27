"""Execution summary over planned DAG waves."""

from src.planner import schedule_waves


def summarize_plan(deps: dict[str, list[str]]) -> dict[str, int | list[list[str]]]:
    waves = schedule_waves(deps)
    return {
        "waves": waves,
        "wave_count": len(waves),
        "total_tasks": sum(len(w) for w in waves),
    }
