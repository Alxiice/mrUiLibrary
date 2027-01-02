"""Tests of the window, through the example."""
import gc

import pytest
from PySide6.QtCore import QObject, Qt, QTimer
from PySide6.QtGui import QImage
from PySide6.QtQuick import QQuickImageProvider
from PySide6.QtTest import QTest

from demoWindow import DemoWindow
from mrUiLibrary import bringForward, createEngine, loadWindow, openWindow


@pytest.fixture
def window(qmlWarnings):
    """The window of the demo."""
    demo = DemoWindow()
    yield demo.window


def testWindowReceivesItsProperties(window):
    assert window.isVisible()
    assert window.title() == "UiDemo_1 - Square"


@pytest.mark.parametrize("state", [Qt.WindowNoState, Qt.WindowMaximized])
def testFullScreenGoesBackToTheSameWindow(window, state):
    window.setWindowState(state)
    QTest.keyClick(window, Qt.Key_F11)
    assert window.windowState() == Qt.WindowFullScreen
    QTest.keyClick(window, Qt.Key_F11)
    assert window.windowState() == state


def testDisabledTextIsDarker(openQml):
    window = openQml("import QtQuick.Controls\nimport MrUiLibrary\nEditorWindow {\n"
                     "Button { id: button; enabled: false }\n"
                     "title: `${button.palette.buttonText}` }")
    assert window.title() == "#767676"


def testWindowHasTheOtherColorsOfMeshroom(openQml):
    window = openQml("import QtQuick\nimport MrUiLibrary\nEditorWindow {\n"
                     "title: [palette.alternateBase, palette.mid, palette.shadow, palette.link,\n"
                     "palette.disabled.highlight, palette.disabled.highlightedText].join() }")
    assert window.title() == "#2e2f30,#45484c,#000000,#4ea6ff,#505050,#7f7f7f"


def testBringForwardRestoresAMinimizedWindow(window):
    window.showMinimized()
    bringForward(window)
    assert window.windowState() == Qt.WindowNoState


def testWindowKeepsTheObjectsOfItsPropertiesUntilItCloses(openQml):
    window = openQml("import QtQml\nimport MrUiLibrary\nEditorWindow {\n"
                     "required property QtObject backend\ntitle: backend.objectName }",
                     backend=QObject(objectName="backend"))
    gc.collect()
    assert window.title() == "backend"
    # After the test, QML reports an error if the object is deleted before the window.


def testWindowIsDeletedWhenTheApplicationStops(app, window):
    """Otherwise, Python can delete the objects of its properties first, and QML reports errors."""
    deleted = []
    window.destroyed.connect(lambda: deleted.append("window"))
    QTimer.singleShot(0, app.quit)
    app.exec()
    assert deleted == ["window"]


def testPluginAddsAnImageProviderToTheEngine(qmlWarnings, tmp_path):
    class Provider(QQuickImageProvider):
        def requestImage(self, address, size, requestedSize):
            return QImage(int(address), 1, QImage.Format_RGB888)

    path = tmp_path / "Main.qml"
    path.write_text("import QtQuick\nimport MrUiLibrary\nEditorWindow {\n"
                    "Image { id: image; source: 'image://plugin/12' }\n"
                    "title: image.implicitWidth }")
    engine = createEngine()
    provider = Provider(QQuickImageProvider.Image)
    engine.addImageProvider("plugin", provider)
    loadWindow(engine, path)
    assert engine.rootObjects()[0].title() == "12"


def testFileWithAnErrorIsReported(app, tmp_path):
    path = tmp_path / "Broken.qml"
    path.write_text("import MrUiLibrary\nEditorWindow { missing: 1 }")
    with pytest.raises(RuntimeError, match="non-existent property"):
        openWindow(path)
