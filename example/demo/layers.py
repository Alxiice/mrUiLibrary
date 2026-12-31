"""Demo that edits a list of layers and saves it in its node. The interface is in Layers.qml."""
import json
import sys
import time
from collections.abc import Callable
from dataclasses import asdict, dataclass, replace
from itertools import count
from typing import Any

from PySide6.QtCore import Property, QObject, Signal, Slot

from demo.run import runDemo
from mrUiLibrary import BackgroundTask, ErrorCatcher, Session, UndoStack

COLORS: tuple[str, ...] = ("#2a82da", "#d9534f", "#5cb85c", "#e0a33c")


@dataclass(frozen=True)
class Layer:
    """A colored square."""

    name: str
    color: str = COLORS[0]
    opacity: float = 1
    visible: bool = True


START: tuple[Layer, ...] = (
    Layer("Front", COLORS[1], 0.6), Layer("Middle", COLORS[2]), Layer("Back"))


def fromJson(text: str) -> tuple[Layer, ...]:
    """Return the layers of a node, or raise a ValueError."""
    try:
        return tuple(Layer(**values) for values in json.loads(text))
    except TypeError as error:
        raise ValueError(f"Invalid layers: {error}") from error


def toJson(layers: tuple[Layer, ...]) -> str:
    return json.dumps([asdict(layer) for layer in layers])


def loadSlowly(report: Callable[[float, str], None]) -> Layer:
    """Return a layer after some time, like the reading of a large file."""
    for step in range(10):
        report(step / 10, f"Loading the layer ({step + 1} of 10)")
        time.sleep(0.2)
    return Layer("Loaded", COLORS[3])


class Backend(QObject):
    """Gives the layers to QML, and keeps each change in the undo stack.

    A state of the stack is a tuple of layers. The first one is on top.
    """

    layersChanged = Signal()
    selectedChanged = Signal()

    def __init__(self, session: Session) -> None:
        super().__init__()
        self._session: Session = session
        self._task: BackgroundTask = BackgroundTask()
        self._selected: int = 0  # -1 when there is no layer.
        self._undoStack: UndoStack = UndoStack(
            fromJson(session.data) if session.data else START)
        if not session.data:
            self._undoStack.resetClean()  # The node does not have the first layers yet.
        self._undoStack.stateChanged.connect(self._onLayersChanged)
        # The layers of the last save.
        self._sentLayers: tuple[Layer, ...] | None = None
        session.saved.connect(self._onSaved)

    @Slot()
    def save(self) -> None:
        """Send the layers to the node."""
        self._sentLayers = self._layers
        self._session.save(toJson(self._layers))

    @Slot()
    def fail(self) -> None:
        """Fail like a mistake in the code, to show what the window does."""
        raise RuntimeError("This error is only a test.")

    @Slot()
    def failInBackground(self) -> None:
        """Fail in the thread of a work."""
        self._task.run(lambda report: self.fail(), self._addOnTop)

    @Slot(int)
    def select(self, index: int) -> None:
        self._selected = index
        self.selectedChanged.emit()

    @Slot()
    def addLayer(self) -> None:
        """Add a layer on top, and select it."""
        names = {layer.name for layer in self._layers}
        name = next(name for number in count(1) if (name := f"Layer {number}") not in names)
        self._addOnTop(Layer(name))

    @Slot()
    def loadLayer(self) -> None:
        """Add a layer that takes time to load."""
        self._task.run(loadSlowly, self._addOnTop)

    @Slot()
    def deleteSelected(self) -> None:
        layers = list(self._layers)
        del layers[self._selected]
        self._undoStack.add(tuple(layers))

    @Slot(int)
    def moveSelected(self, offset: int) -> None:
        """Move the selected layer in the list. A negative offset goes up."""
        layers = list(self._layers)
        layer = layers.pop(self._selected)
        self._selected += offset
        layers.insert(self._selected, layer)
        self._undoStack.add(tuple(layers))

    @Slot(int, bool)
    def setVisible(self, index: int, visible: bool) -> None:
        self._undoStack.add(self._copyAndChange(index, visible=visible))

    @Slot(str)
    def rename(self, name: str) -> None:
        self._undoStack.add(self._copyAndChange(self._selected, name=name))

    @Slot(str)
    def previewColor(self, color: str) -> None:
        self._undoStack.preview(self._copyAndChange(self._selected, color=color))

    @Slot(str)
    def setColor(self, color: str) -> None:
        self._undoStack.add(self._copyAndChange(self._selected, color=color))

    @Slot(float)
    def previewOpacity(self, opacity: float) -> None:
        """Show an opacity during a drag, without an undo step."""
        self._undoStack.preview(self._copyAndChange(self._selected, opacity=opacity))

    @Slot(float)
    def setOpacity(self, opacity: float) -> None:
        self._undoStack.add(self._copyAndChange(self._selected, opacity=opacity))

    @property
    def _layers(self) -> tuple[Layer, ...]:
        return self._undoStack.state

    def _addOnTop(self, layer: Layer) -> None:
        self._selected = 0
        self._undoStack.add((layer, *self._layers))

    def _copyAndChange(self, index: int, **values: Any) -> tuple[Layer, ...]:
        """Return the layers, with other values in one of them."""
        layers = list(self._layers)
        layers[index] = replace(layers[index], **values)
        return tuple(layers)

    def _onSaved(self) -> None:
        # The layers may have changed since they were sent.
        if self._layers is self._sentLayers:
            self._undoStack.setClean()

    def _onLayersChanged(self) -> None:
        # Undoing can remove the selected layer, or bring back the first one.
        self._selected = min(max(self._selected, 0), len(self._layers) - 1)
        self.layersChanged.emit()
        self.selectedChanged.emit()

    undoStack = Property(QObject, lambda self: self._undoStack, constant=True)
    task = Property(QObject, lambda self: self._task, constant=True)
    background = Property(str, lambda self: self._session.inputs.get("background", "#16181a"),
                          constant=True)
    layers = Property(list, lambda self: [asdict(layer) for layer in self._layers],
                      notify=layersChanged)
    selected = Property(int, lambda self: self._selected, notify=selectedChanged)


if __name__ == "__main__":
    sys.exit(runDemo("Layers.qml", lambda session: {
        "backend": Backend(session), "session": session, "errors": ErrorCatcher()}))
