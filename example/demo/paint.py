"""Demo that paints, and keeps its strokes in its node. The interface is in Paint.qml."""
import sys
from dataclasses import replace

from PySide6.QtCore import Property, QObject, QPointF, Signal, Slot
from PySide6.QtGui import QImage
from PySide6.QtQuick import QQuickImageProvider

from demo.painting import Stroke, addStroke, drawLine, fromJson, makeBlank, toJson
from demo.run import runDemo
from mrUiLibrary import Session, UndoStack


class PaintingProvider(QQuickImageProvider):
    """Gives the current image to the window."""

    def __init__(self) -> None:
        super().__init__(QQuickImageProvider.ImageType.Image)
        self.image: QImage = makeBlank().image

    def requestImage(self, address, size, requestedSize) -> QImage:
        return self.image


class Backend(QObject):
    """Paints the strokes, and keeps the painting after each one in the undo stack."""

    changed = Signal()

    def __init__(self, session: Session, provider: PaintingProvider) -> None:
        super().__init__()
        self._provider: PaintingProvider = provider
        self._version: int = 0
        self._points: list[tuple[float, float]] = []  # Those of the current stroke.
        painting = fromJson(session.data, session.readData)
        self._undoStack: UndoStack = UndoStack(painting)
        self._undoStack.stateChanged.connect(self._showImage)
        self._showImage()
        session.startWork(painting, lambda work: toJson(work, session.writeData))
        self._undoStack.stepChanged.connect(lambda: session.setWork(self._undoStack.state))

    @Slot(QPointF, QPointF, str)
    def paintLine(self, start: QPointF, end: QPointF, color: str) -> None:
        """Paint a part of a stroke, without an undo step."""
        self._points.append(end.toTuple())
        image = QImage(self._undoStack.state.image)
        drawLine(image, color, start, end)
        self._undoStack.preview(replace(self._undoStack.state, image=image))

    @Slot(str)
    def endStroke(self, color: str) -> None:
        self._undoStack.add(addStroke(self._undoStack.state, Stroke(color, tuple(self._points))))
        self._points.clear()

    def _showImage(self) -> None:
        self._provider.image = self._undoStack.state.image
        self._version += 1
        self.changed.emit()

    undoStack = Property(QObject, lambda self: self._undoStack, constant=True)
    # Qt asks for the image again when its address changes.
    imageAddress = Property(str, lambda self: f"image://painting/{self._version}", notify=changed)


if __name__ == "__main__":
    provider = PaintingProvider()
    sys.exit(runDemo("Paint.qml", lambda session: {
        "backend": Backend(session, provider), "session": session}, {"painting": provider}))
