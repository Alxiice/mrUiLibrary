"""The windows of the demos, used with the mouse and the keyboard."""
from PySide6.QtCore import QPointF, Qt
from PySide6.QtTest import QTest

from demo import square
from demo.run import DEMO_FOLDER
from mrUiLibrary import Bookmarks, createEngine, loadWindow


class DemoWindow:
    """An open demo, with shortcuts to what the tests look at."""

    def __init__(self, nodeLabel="UiDemo_1", mainFile="Square.qml", imageProviders={},
                 **properties):
        if mainFile == "Square.qml":
            properties["backend"] = square.Backend()
        if mainFile == "Components.qml":
            properties["bookmarks"] = Bookmarks("test")
        self.backend = properties.get("backend")
        self.engine = createEngine()
        for name, provider in imageProviders.items():
            self.engine.addImageProvider(name, provider)
        loadWindow(self.engine, DEMO_FOLDER / mainFile, nodeLabel=nodeLabel, **properties)
        self.window = self.engine.rootObjects()[0]
        self.activate()

    def activate(self):
        """Give the keyboard to this window."""
        self.window.requestActivate()
        assert QTest.qWaitForWindowActive(self.window)

    def find(self, name):
        """Return the QML item that has this object name."""
        items = [self.window.contentItem()]
        for item in items:  # The list grows with the children of each item.
            if item.objectName() == name:
                return item
            items.extend(item.childItems())
        raise LookupError(f"No item is named '{name}'.")

    def press(self, key, modifier=Qt.NoModifier):
        QTest.keyClick(self.window, key, modifier)

    def click(self, name, x=10, y=10, button=Qt.LeftButton):
        """Click a point of an item."""
        position = self.find(name).mapToScene(QPointF(x, y)).toPoint()
        QTest.mouseClick(self.window, button, pos=position)
