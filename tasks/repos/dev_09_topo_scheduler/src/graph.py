"""DAG adjacency and in-degree builder."""


def build_graph(deps: dict[str, list[str]]) -> tuple[dict[str, list[str]], dict[str, int]]:
    """Convert {task: [prereqs]} into (dependents, in_degree)."""
    dependents: dict[str, list[str]] = {node: [] for node in deps}
    in_degree: dict[str, int] = {node: 0 for node in deps}
    for node, prereqs in deps.items():
        for pre in prereqs:
            if pre not in deps:
                raise ValueError(f"unknown dependency: {pre}")
            dependents[pre].append(node)
            in_degree[node] += 1
    return dependents, in_degree
