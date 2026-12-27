from src.index import TagIndex


def test_mutating_returned_tags_does_not_leak():
    idx = TagIndex()
    idx.tag("doc1", "python")
    view = idx.tags_for("doc1")
    view.append("corrupted")
    assert idx.tags_for("doc1") == ["python"]
