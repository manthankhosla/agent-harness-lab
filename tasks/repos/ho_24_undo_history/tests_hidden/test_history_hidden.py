from src.history import UndoEditor


def test_multiple_undos_and_empty_stack():
    ed = UndoEditor([])
    assert ed.undo() is False
    ed.append("a")
    ed.append("b")
    ed.append("c")
    assert ed.undo() is True
    assert ed.doc.lines == ["a", "b"]
    assert ed.undo() is True
    assert ed.doc.lines == ["a"]
