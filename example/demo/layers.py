"""Demo that edits a list of layers and saves it in its node. The interface is in Layers.qml."""
import json
import sys
from dataclasses import asdict, dataclass, replace
from itertools import count

from PySide6.QtCore import Property, QObject, Signal, Slot

from demo.run import runDemo
from mrUiLibrary import ErrorCatcher, UndoStack

COLORS = ("#2a82da", "#d9534f", "#5cb85c", "#e0a33c")


@dataclass(frozen=True)
class Layer:
    """A colored square."""

    name: str
    color: str = COLORS[0]
    opacity: float = 1
    visible: bool = True


START = (Layer("Front", COLORS[1], 0.6), Layer("Middle", COLORS[2]), Layer("Back"))


def fromJson(text):
    """Return the layers of a node, or raise a ValueError."""
    try:
        return tuple(Layer(**values) for values in json.loads(text))
    except TypeError as error:
        raise ValueError(f"Invalid layers: {error}") from error


def toJson(layers):
    return json.dumps([asdict(layer) for layer in layers])


class Backend(QObject):
    """Gives the layers to QML, and keeps each change in the undo stack.

    A state of the stack is a tuple of layers. The first one is on top.
    """

    layersChanged = Signal()
    selectedChanged = Signal()

    def __init__(self, session):
        super().__init__()
        self._session = session
        self._selected = 0  # -1 when there is no layer.
        self._undoStack = UndoStack(fromJson(session.data) if session.data else START)
        if not session.data:
            self._undoStack.resetClean()  # The node does not have the first layers yet.
        self._undoStack.indexChanged.connect(self._onLayersChanged)
        self._sentLayers = None  # The layers of the last save.
        session.saved.connect(self._onSaved)

    @Slot()
    def save(self):
        """Send the layers to the node."""
        self._sentLayers = self._layers
        self._session.save(toJson(self._layers))

    @Slot()
    def fail(self):
        """Fail like a mistake in the code, to show what the window does."""
        raise RuntimeError("This error is only a test.")

    @Slot(int)
    def select(self, index):
        self._selected = index
        self.selectedChanged.emit()

    @Slot()
    def addLayer(self):
        """Add a layer on top, and select it."""
        names = {layer.name for layer in self._layers}
        name = next(name for number in count(1) if (name := f"Layer {number}") not in names)
        self._selected = 0
        self._undoStack.add((Layer(name), *self._layers))

    @Slot()
    def deleteSelected(self):
        layers = list(self._layers)
        del layers[self._selected]
        self._undoStack.add(tuple(layers))

    @Slot(int)
    def moveSelected(self, offset):
        """Move the selected layer in the list. A negative offset goes up."""
        layers = list(self._layers)
        layer = layers.pop(self._selected)
        self._selected += offset
        layers.insert(self._selected, layer)
        self._undoStack.add(tuple(layers))

    @Slot(int, bool)
    def setVisible(self, index, visible):
        self._change(index, visible=visible)

    @Slot(str)
    def rename(self, name):
        self._change(self._selected, name=name)

    @Slot(str)
    def setColor(self, color):
        self._change(self._selected, color=color)

    @Slot(float)
    def setOpacity(self, opacity):
        self._change(self._selected, opacity=round(max(0, min(opacity, 1)), 2))

    @property
    def _layers(self):
        return self._undoStack.state

    def _change(self, index, **values):
        """Replace a layer by a copy with other values, if they are new."""
        layers = list(self._layers)
        layers[index] = replace(layers[index], **values)
        if layers[index] != self._layers[index]:
            self._undoStack.add(tuple(layers))

    def _onSaved(self):
        # The layers may have changed since they were sent.
        if self._layers is self._sentLayers:
            self._undoStack.setClean()

    def _onLayersChanged(self):
        # Undoing can remove the selected layer, or bring back the first one.
        self._selected = min(max(self._selected, 0), len(self._layers) - 1)
        self.layersChanged.emit()
        self.selectedChanged.emit()

    undoStack = Property(QObject, lambda self: self._undoStack, constant=True)
    background = Property(str, lambda self: self._session.inputs.get("background", "#16181a"),
                          constant=True)
    colors = Property(list, lambda self: list(COLORS), constant=True)
    layers = Property(list, lambda self: [asdict(layer) for layer in self._layers],
                      notify=layersChanged)
    selected = Property(int, lambda self: self._selected, notify=selectedChanged)


if __name__ == "__main__":
    sys.exit(runDemo("Layers.qml", lambda session: {
        "backend": Backend(session), "session": session, "errors": ErrorCatcher()}))
