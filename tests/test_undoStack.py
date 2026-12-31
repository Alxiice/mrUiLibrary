"""Tests of the undo stack."""
from mrUiLibrary import UndoStack


def testUndoAndRedoGoThroughTheStates(app):
    stack = UndoStack("a")
    stack.add("b")
    stack.add("c")
    shown = []
    stack.indexChanged.connect(lambda: shown.append(stack.state))
    for move in (stack.undo, stack.undo, stack.undo, stack.redo, stack.redo, stack.redo):
        move()
    assert shown == ["b", "a", "b", "c"]  # Nothing changes at the ends.


def testButtonsFollowThePosition(app):
    stack = UndoStack("a")
    assert (stack.canUndo(), stack.canRedo()) == (False, False)
    stack.add("b")
    assert (stack.canUndo(), stack.canRedo()) == (True, False)
    stack.undo()
    assert (stack.canUndo(), stack.canRedo()) == (False, True)


def testAChangeAfterAnUndoReplacesWhatWasUndone(app):
    stack = UndoStack("a")
    stack.add("b")
    stack.add("c")
    stack.undo()
    stack.undo()
    stack.add("d")
    assert (stack.state, stack.canRedo()) == ("d", False)
    stack.undo()
    assert stack.state == "a"
