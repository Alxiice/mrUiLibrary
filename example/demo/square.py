"""Demo that edits a square, with an undo stack. The interface is in Square.qml."""
import sys
from dataclasses import dataclass, replace
from typing import Any

from PySide6.QtCore import Property, QObject, Signal, Slot

from demo.run import runDemo
from mrUiLibrary import UndoStack

SMALLEST, LARGEST = 20, 400


@dataclass(frozen=True)
class Square:
    """The square that the demo edits."""

    name: str = "Square"
    color: str = "#2a82da"
    size: int = 200
    visible: bool = True


class Backend(QObject):
    """Gives the square to QML, and keeps each change in the undo stack."""

    squareChanged = Signal()

    def __init__(self) -> None:
        super().__init__()
        self._undoStack: UndoStack = UndoStack(Square())
        self._undoStack.indexChanged.connect(self.squareChanged)

    @Slot(str)
    def setName(self, name: str) -> None:
        self._change(name=name)

    @Slot(str)
    def setColor(self, color: str) -> None:
        self._change(color=color)

    @Slot(float)  # An int would overflow before the limits apply.
    def setSize(self, size: float) -> None:
        self._change(size=int(max(SMALLEST, min(size, LARGEST))))

    @Slot(bool)
    def setVisible(self, visible: bool) -> None:
        self._change(visible=visible)

    def _change(self, **values: Any) -> None:
        """Add a state to the undo stack, if these values are new."""
        square = replace(self._undoStack.state, **values)
        if square != self._undoStack.state:
            self._undoStack.add(square)

    undoStack = Property(QObject, lambda self: self._undoStack, constant=True)
    name = Property(str, lambda self: self._undoStack.state.name, notify=squareChanged)
    color = Property(str, lambda self: self._undoStack.state.color, notify=squareChanged)
    size = Property(int, lambda self: self._undoStack.state.size, notify=squareChanged)
    visible = Property(bool, lambda self: self._undoStack.state.visible, notify=squareChanged)


if __name__ == "__main__":
    sys.exit(runDemo("Square.qml", lambda session: {"backend": Backend()}))
