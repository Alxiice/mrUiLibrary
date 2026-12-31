"""Tests of the window, through the example."""
import gc
from pathlib import Path

import pytest
from PySide6.QtCore import QObject, Qt
from PySide6.QtTest import QTest

from mrUiLibrary import bringForward, openWindow

DEMO_FILE = Path(__file__).parents[1] / "example" / "demo" / "Main.qml"


@pytest.fixture
def window(qmlWarnings):
    """The window of the demo."""
    engine = openWindow(DEMO_FILE, nodeLabel="UiDemo_1")
    window = engine.rootObjects()[0]
    window.requestActivate()  # Keys need the active window.
    assert QTest.qWaitForWindowActive(window)
    yield window


def testWindowReceivesItsProperties(window):
    assert window.isVisible()
    assert window.title() == "UiDemo_1 - mrUiLibrary demo"


@pytest.mark.parametrize("state", [Qt.WindowNoState, Qt.WindowMaximized])
def testFullScreenGoesBackToTheSameWindow(window, state):
    window.setWindowState(state)
    QTest.keyClick(window, Qt.Key_F11)
    assert window.windowState() == Qt.WindowFullScreen
    QTest.keyClick(window, Qt.Key_F11)
    assert window.windowState() == state


def testDisabledTextIsDarker(qmlWarnings, tmp_path):
    path = tmp_path / "Main.qml"
    path.write_text("import QtQuick.Controls\nimport MrUiLibrary\nEditorWindow {\n"
                    "Button { id: button; enabled: false }\n"
                    "title: `${button.palette.buttonText}` }")
    engine = openWindow(path)
    assert engine.rootObjects()[0].title() == "#767676"


def testBringForwardRestoresAMinimizedWindow(window):
    window.showMinimized()
    bringForward(window)
    assert window.windowState() == Qt.WindowNoState


def testWindowKeepsTheObjectsOfItsPropertiesUntilItCloses(qmlWarnings, tmp_path):
    path = tmp_path / "Main.qml"
    path.write_text("import QtQml\nimport MrUiLibrary\nEditorWindow {\n"
                    "required property QtObject backend\ntitle: backend.objectName }")
    engine = openWindow(path, backend=QObject(objectName="backend"))
    gc.collect()
    assert engine.rootObjects()[0].title() == "backend"
    del engine  # QML would report an error if the object was deleted before the window.


def testSeveralWindowsCanBeOpen(window):
    engine = openWindow(DEMO_FILE, nodeLabel="UiDemo_2")
    assert window.isVisible() and engine.rootObjects()[0].isVisible()


def testFileWithAnErrorIsReported(app, tmp_path):
    path = tmp_path / "Broken.qml"
    path.write_text("import MrUiLibrary\nEditorWindow { missing: 1 }")
    with pytest.raises(RuntimeError, match="non-existent property"):
        openWindow(path)
