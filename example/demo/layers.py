"""Demo that edits a list of layers, with an undo stack. The interface is in Layers.qml."""
import sys
from dataclasses import asdict, dataclass, replace
from itertools import count

from PySide6.QtCore import Property, QObject, Signal, Slot

from demo.run import runDemo
from mrUiLibrary import UndoStack

COLORS = ("#2a82da", "#d9534f", "#5cb85c", "#e0a33c")


@dataclass(frozen=True)
class Layer:
    """A colored square."""

    name: str
    color: str = COLORS[0]
    opacity: float = 1
    visible: bool = True


START = (Layer("Front", COLORS[1], 0.6), Layer("Middle", COLORS[2]), Layer("Back"))


class Backend(QObject):
    """Gives the layers to QML, and keeps each change in the undo stack.

    A state of the stack is a tuple of layers. The first one is on top.
    """

    layersChanged = Signal()
    selectedChanged = Signal()

    def __init__(self):
        super().__init__()
        self._selected = 0  # -1 when there is no layer.
        self._undoStack = UndoStack(START)
        self._undoStack.indexChanged.connect(self._onLayersChanged)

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

    def _onLayersChanged(self):
        # Undoing can remove the selected layer, or bring back the first one.
        self._selected = min(max(self._selected, 0), len(self._layers) - 1)
        self.layersChanged.emit()
        self.selectedChanged.emit()

    undoStack = Property(QObject, lambda self: self._undoStack, constant=True)
    colors = Property(list, lambda self: list(COLORS), constant=True)
    layers = Property(list, lambda self: [asdict(layer) for layer in self._layers],
                      notify=layersChanged)
    selected = Property(int, lambda self: self._selected, notify=selectedChanged)


if __name__ == "__main__":
    sys.exit(runDemo("Layers.qml", Backend))
