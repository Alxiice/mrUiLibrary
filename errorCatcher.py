"""Errors of Python, for the window to show them."""
import sys
import threading
from types import TracebackType

from PySide6.QtCore import Property, QObject, Signal, Slot


class ErrorCatcher(QObject):
    """Keeps the last error that no code has handled, such as in a function called by a click.

    Qt continues after such an error, and only writes it in the console, where nobody sees it.
    """

    messageChanged = Signal()
    _caught = Signal(str)

    def __init__(self) -> None:
        super().__init__()
        self._message: str = ""
        # An error can come from a thread, and Qt brings its message to the thread of the window.
        self._caught.connect(self._setMessage)
        sys.excepthook = self._onError
        threading.excepthook = lambda error: self._onError(
            error.exc_type, error.exc_value,  # pyright: ignore[reportArgumentType]
            error.exc_traceback)

    @Slot()
    def clear(self) -> None:
        self._setMessage("")

    def _onError(self, kind: type[BaseException], error: BaseException,
                 trace: TracebackType | None) -> None:
        sys.__excepthook__(kind, error, trace)  # The details stay in the console.
        self._caught.emit(f"{kind.__name__}: {error}")

    def _setMessage(self, message: str) -> None:
        self._message = message
        self.messageChanged.emit()

    message = Property(str, lambda self: self._message, notify=messageChanged)
