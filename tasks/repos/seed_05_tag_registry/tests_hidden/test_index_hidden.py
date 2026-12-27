from src.index import TagIndex


def test_missing_item_and_deduplication():
    idx = TagIndex()
    missing = idx.tags_for("unknown")
    missing.append("x")
    assert idx.tags_for("unknown") == []
    idx.tag("a", "t1", "t1", "t2")
    assert idx.tags_for("a") == ["t1", "t2"]
