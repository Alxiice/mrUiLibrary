"""Data and actions of the demo. The interface is in Main.qml."""
from dataclasses import dataclass, replace

from PySide6.QtCore import Property, QObject, Signal, Slot

from mrUiLibrary import UndoStack


@dataclass(frozen=True)
class Square:
    """The square that the demo edits."""

    color: str = "#2a82da"


class Backend(QObject):
    """Gives the square to QML, and keeps each change in the undo stack."""

    squareChanged = Signal()

    def __init__(self):
        super().__init__()
        self._undoStack = UndoStack(Square())
        self._undoStack.indexChanged.connect(self.squareChanged)

    @Slot(str)
    def setColor(self, color):
        self._change(color=color)

    def _change(self, **values):
        """Add a state to the undo stack, if these values are new."""
        square = replace(self._undoStack.state, **values)
        if square != self._undoStack.state:
            self._undoStack.add(square)

    undoStack = Property(QObject, lambda self: self._undoStack, constant=True)
    color = Property(str, lambda self: self._undoStack.state.color, notify=squareChanged)
