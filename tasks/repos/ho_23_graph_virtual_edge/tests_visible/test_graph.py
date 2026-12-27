from src.graph import with_virtual_edge


def test_original_graph_unmodified():
    base = {"a": ["b"], "b": []}
    sim = with_virtual_edge(base, "a", "c")
    assert sim["a"] == ["b", "c"]
    assert base["a"] == ["b"]
