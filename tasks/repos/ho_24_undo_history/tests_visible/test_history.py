from src.history import UndoEditor


def test_undo_restores_previous_lines():
    ed = UndoEditor(["one"])
    ed.append("two")
    assert ed.doc.lines == ["one", "two"]
    assert ed.undo() is True
    assert ed.doc.lines == ["one"]
