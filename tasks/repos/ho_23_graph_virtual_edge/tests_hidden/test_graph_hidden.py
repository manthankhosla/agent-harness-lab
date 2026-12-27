from src.graph import with_virtual_edge


def test_duplicate_edge_and_new_nodes():
    base = {"x": ["y"], "y": []}
    sim1 = with_virtual_edge(base, "x", "y")
    assert sim1["x"] == ["y"]
    sim2 = with_virtual_edge(base, "m", "n")
    assert "m" in sim2 and "m" not in base
