"""Undo and redo of the changes made in a window."""
from typing import Any

from PySide6.QtCore import Signal, Slot
from PySide6.QtGui import QUndoCommand, QUndoStack


class UndoStack(QUndoStack):
    """Successive states of what the window edits, and the current one.

    A state is any object that is never modified, like a tuple or a frozen dataclass. It should
    share what did not change with the state before it, to take less memory.

    The states are compared with `==`, which NumPy arrays do not support. So a state holds them in a
    dataclass with `eq=False`.
    """

    stateChanged = Signal()  # The window must show another state.
    stepChanged = Signal()  # The same, but not for a preview.

    def __init__(self, state: Any) -> None:
        super().__init__()
        self.state: Any = state
        self._stepState: Any = state  # The current state, without the preview.
        self.indexChanged.connect(self.stateChanged)
        self.indexChanged.connect(self.stepChanged)

    def preview(self, state: Any) -> None:
        """Show a state without an undo step, for example during a drag. Call `add` at the end."""
        self.state = state
        self.stateChanged.emit()

    @Slot()
    def cancelPreview(self) -> None:
        """Show again the state before the preview."""
        self.preview(self._stepState)

    def add(self, state: Any) -> None:
        """Make this state the current one. The states that were undone are lost.

        A state that is equal to the one before the preview adds no undo step.
        """
        if state == self._stepState:
            self.cancelPreview()
        else:
            self.push(_Change(self, self._stepState, state))

    def _setStep(self, state: Any) -> None:
        self.state = self._stepState = state


class _Change(QUndoCommand):
    """The change from a state of a stack to another one."""

    def __init__(self, stack: UndoStack, before: Any, after: Any) -> None:
        super().__init__()
        self._stack: UndoStack = stack
        self._before: Any = before
        self._after: Any = after

    def undo(self) -> None:
        self._stack._setStep(self._before)

    def redo(self) -> None:
        """Qt also calls this when the change is added to the stack."""
        self._stack._setStep(self._after)
