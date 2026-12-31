"""Errors of Python, for the window to show them."""
import sys

from PySide6.QtCore import Property, QObject, Signal, Slot


class ErrorCatcher(QObject):
    """Keeps the last error that no code has handled, such as in a function called by a click.

    Qt continues after such an error, and only writes it in the console, where nobody sees it.
    """

    messageChanged = Signal()

    def __init__(self):
        super().__init__()
        self._message = ""
        sys.excepthook = self._onError

    @Slot()
    def clear(self):
        self._setMessage("")

    def _onError(self, kind, error, trace):
        sys.__excepthook__(kind, error, trace)  # The details stay in the console.
        self._setMessage(f"{kind.__name__}: {error}")

    def _setMessage(self, message):
        self._message = message
        self.messageChanged.emit()

    message = Property(str, lambda self: self._message, notify=messageChanged)
