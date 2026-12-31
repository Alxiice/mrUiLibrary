"""A job that takes time, done while the window stays usable."""
from collections.abc import Callable
from functools import partial
from threading import Thread
from typing import Any

from PySide6.QtCore import Property, QObject, Signal

Report = Callable[[float, str], None]


class BackgroundTask(QObject):
    """Does one job at a time in a thread, and gives its progress to a `TaskProgress`."""

    changed = Signal()
    _reported = Signal(float, str)
    _ended = Signal(object)

    def __init__(self) -> None:
        super().__init__()
        self._isRunning: bool = False
        self._progress: float = 0
        self._text: str = ""
        # The signals come from the thread of the job, and Qt brings them to the one of the window.
        self._reported.connect(self._onReported)
        self._ended.connect(self._onEnded)

    def run(self, job: Callable[[Report], Any], onDone: Callable[[Any], None]) -> None:
        """Start a job, then give its result to `onDone`, in the thread of the window.

        job: function called in the thread. It receives a function to say its progress, as in
            `report(0.5, "Loading textures")`. It must not use the window or its backend.
            After an error, `onDone` is not called, and an `ErrorCatcher` shows the error.
        """
        if self._isRunning:
            raise RuntimeError("A job is already running.")  # The older result could come last.
        self._isRunning = True
        self._onReported(0, "")
        Thread(target=self._runJob, args=(job, onDone), daemon=True).start()

    def _runJob(self, job: Callable[[Report], Any], onDone: Callable[[Any], None]) -> None:
        finish = None
        try:
            finish = partial(onDone, job(self._reported.emit))
        finally:
            self._ended.emit(finish)

    def _onReported(self, progress: float, text: str) -> None:
        self._progress = progress
        self._text = text
        self.changed.emit()

    def _onEnded(self, finish: Callable[[], None] | None) -> None:
        self._isRunning = False
        self.changed.emit()
        if finish:
            finish()

    isRunning = Property(bool, lambda self: self._isRunning, notify=changed)
    progress = Property(float, lambda self: self._progress, notify=changed)
    text = Property(str, lambda self: self._text, notify=changed)
