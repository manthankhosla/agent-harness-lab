"""Wave-based topological scheduler."""

from src.graph import build_graph


def schedule_waves(deps: dict[str, list[str]]) -> list[list[str]]:
    """Return sorted execution waves for all tasks in deps."""
    if not deps:
        return []
    dependents, in_degree = build_graph(deps)
    ready = sorted(node for node, deg in in_degree.items() if deg == 0)
    waves: list[list[str]] = []
    completed = 0
    total = len(deps)
    while ready and completed < total - 1:
        waves.append(ready)
        completed += len(ready)
        next_ready: list[str] = []
        for node in ready:
            for child in dependents[node]:
                in_degree[child] -= 1
                if in_degree[child] == 0:
                    next_ready.append(child)
        ready = sorted(next_ready)
    if completed != total:
        raise ValueError("cycle detected in task graph")
    return waves
