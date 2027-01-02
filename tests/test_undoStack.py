"""Tests of the undo stack, alone and in the windows."""
from PySide6.QtCore import Qt

from demoWindow import DemoWindow
from mrUiLibrary import UndoStack

REDO = Qt.ControlModifier | Qt.ShiftModifier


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


def testGoingToAnyStep(app):
    stack = UndoStack("a")
    stack.add("b", "First")
    stack.add("c")
    assert (stack.stepNames, stack.currentStep) == (["Open the editor", "First", "Change"], 2)
    shown = []
    stack.stateChanged.connect(lambda: shown.append(stack.state))
    stack.setIndex(0)
    assert (stack.currentStep, len(stack.stepNames)) == (0, 3)
    stack.setIndex(2)
    assert shown == ["a", "c"]  # Not the steps between them.
    stack.setIndex(1)
    stack.add("d", "Last")
    assert stack.stepNames == ["Open the editor", "First", "Last"]


def testPreviewIsShownWithoutAnUndoStep(app):
    stack = UndoStack("a")
    shown, steps = [], []
    stack.stateChanged.connect(lambda: shown.append(stack.state))
    stack.stepChanged.connect(lambda: steps.append(stack.state))
    stack.preview("b")
    stack.preview("c")
    assert not stack.canUndo() and steps == []
    stack.add("c")
    assert stack.count() == 1 and steps == ["c"]
    stack.undo()
    assert shown == ["b", "c", "c", "a"]


def testSameStateAddsNoUndoStep(app):
    first = ("a",)
    stack = UndoStack(first)
    stack.preview(("b",))
    stack.add(("a",))  # The drag went back to where it started.
    assert stack.state is first and not stack.canUndo()


def testUndoDuringAPreviewForgetsIt(app):
    stack = UndoStack("a")
    stack.add("b")
    stack.preview("c")
    stack.undo()
    assert stack.state == "a"
    stack.redo()
    assert stack.state == "b"


def testCanceledPreviewLeavesNoStep():
    start = ("a",)
    stack = UndoStack(start)
    stack.preview(("b",))
    stack.cancelPreview()
    assert stack.state is start and stack.count() == 0


def testKeysUndoOnlyInTheirWindow(qmlWarnings):
    red, green, blue = "#d9534f", "#5cb85c", "#2a82da"
    first, second = DemoWindow("UiDemo_1"), DemoWindow("UiDemo_2")

    def colors():
        """Return the color on the screen of the square of each window."""
        return [demo.find("square").property("color").name() for demo in (first, second)]

    first.click("RedButton")
    second.click("RedButton")
    second.click("GreenButton")
    assert colors() == [red, green]
    first.activate()
    first.press(Qt.Key_Z, Qt.ControlModifier)
    assert colors() == [blue, green]
    second.activate()
    second.press(Qt.Key_Z, Qt.ControlModifier)
    assert colors() == [blue, red]
    second.press(Qt.Key_Z, REDO)
    assert colors() == [blue, green]
    first.activate()
    first.press(Qt.Key_Z, REDO)
    assert colors() == [red, green]
