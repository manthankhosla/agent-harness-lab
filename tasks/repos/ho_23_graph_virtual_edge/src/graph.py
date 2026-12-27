"""Graph simulation helpers."""

from src.node import copy_adj


def with_virtual_edge(adj: dict[str, list[str]], src: str, dst: str) -> dict[str, list[str]]:
    """Return a new adjacency map with directed edge src -> dst added."""
    cloned = copy_adj(adj)
    cloned.setdefault(src, [])
    cloned.setdefault(dst, [])
    if dst not in cloned[src]:
        cloned[src].append(dst)
    return cloned
