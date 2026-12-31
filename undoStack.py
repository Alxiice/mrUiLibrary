"""Undo and redo of the changes made in a window."""
from PySide6.QtGui import QUndoCommand, QUndoStack


class UndoStack(QUndoStack):
    """The undo stack of what a window edits. Each window has its own.

    A state can be any object, and must never be modified: a change makes a new state. It can
    share what did not change with the state before it, to take less memory.
    """

    def __init__(self, state):
        super().__init__()
        self.state = state

    def add(self, state):
        """Make this state the current one. The states that were undone are lost."""
        self.push(_Change(self, state))


class _Change(QUndoCommand):
    """The change from the current state of a stack to another one."""

    def __init__(self, stack, state):
        super().__init__()
        self._stack = stack
        self._before = stack.state
        self._after = state

    def undo(self):
        self._stack.state = self._before

    def redo(self):
        """Qt also calls this when the change is added to the stack."""
        self._stack.state = self._after
