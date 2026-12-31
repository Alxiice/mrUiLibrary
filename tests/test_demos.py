"""Tests of the demos, except the square, which the other tests use."""
import pytest
from PySide6.QtCore import QObject, QPointF, Qt
from PySide6.QtTest import QTest

from demo import layers
from demoWindow import DemoWindow
from mrUiLibrary.window import QML_FOLDER


def openDemo(mainFile, Backend=None):
    demo = DemoWindow(mainFile=mainFile, Backend=Backend)
    demo.window.grabWindow()  # Places the items.
    return demo


@pytest.fixture
def layersDemo(qmlWarnings):
    """The demo of the layers."""
    demo = openDemo("Layers.qml", layers.Backend)
    yield demo


def names(demo):
    return [layer["name"] for layer in demo.backend.layers]


def testComponentsDemoShowsEveryComponent(qmlWarnings):
    demo = openDemo("Components.qml")
    lines = (QML_FOLDER / "MrUiLibrary" / "qmldir").read_text().splitlines()
    components = [line.split()[-3] for line in lines if line.endswith(".qml")]
    assert "BarButton" in components
    for name in components:
        assert demo.find(f"{name}Example").height() > 0


def testComponentsDemoSaysWhatAComponentDid(qmlWarnings):
    demo = openDemo("Components.qml")
    demo.click("textBox")
    QTest.qWait(1)
    demo.click("BarExample", 1, 1)  # Gives the keyboard back.
    demo.press("b")
    assert demo.find("lastAction").property("text") == "BarButton: clicked"


def testPlainWindowUsesTheComponents(qmlWarnings):
    demo = openDemo("PlainWindow.qml")
    demo.press("b")
    assert demo.find("preview").property("font").bold()
    demo.click("textBox")
    QTest.qWait(1)
    demo.press("a")
    demo.press(Qt.Key_Return)
    assert demo.find("preview").property("text") == "a"


def testLayersAreAddedMovedAndDeleted(layersDemo):
    layersDemo.click("newButton")
    assert names(layersDemo) == ["Layer 1", "Front", "Middle", "Back"]
    layersDemo.click("downButton")
    assert names(layersDemo) == ["Front", "Layer 1", "Middle", "Back"]
    assert layersDemo.backend.selected == 1  # The same layer.
    layersDemo.click("deleteButton")
    assert names(layersDemo) == ["Front", "Middle", "Back"]
    for _ in range(3):
        layersDemo.press(Qt.Key_Z, Qt.ControlModifier)
    assert names(layersDemo) == ["Front", "Middle", "Back"]


def testLayersCanAllBeDeleted(layersDemo):
    for _ in range(4):
        layersDemo.press(Qt.Key_Delete)
    assert (names(layersDemo), layersDemo.backend.selected) == ([], -1)
    assert not layersDemo.find("nameBox").property("enabled")
    layersDemo.press(Qt.Key_Z, Qt.ControlModifier)
    assert (names(layersDemo), layersDemo.backend.selected) == (["Back"], 0)


def testDraggedSliderIsOneUndoStep(layersDemo):
    slider = layersDemo.find("opacitySlider")

    def position(ratio):
        return slider.mapToScene(QPointF(slider.width() * ratio, 10)).toPoint()

    QTest.mousePress(layersDemo.window, Qt.LeftButton, pos=position(0.2))
    for ratio in (0.4, 0.5, 1):
        QTest.mouseMove(layersDemo.window, position(ratio))
    assert layersDemo.find("square0").property("opacity") == 1  # Shown before the release.
    assert layersDemo.backend.layers[0]["opacity"] == 0.6
    QTest.mouseRelease(layersDemo.window, Qt.LeftButton, pos=position(1))
    assert layersDemo.backend.layers[0]["opacity"] == 1
    layersDemo.press(Qt.Key_Z, Qt.ControlModifier)
    assert slider.property("value") == pytest.approx(0.6)
    assert not layersDemo.backend.undoStack.canUndo()


def testFirstLayerIsOnTop(layersDemo):
    # A place where the middle layer is over the back one, outside of the front one.
    position = layersDemo.find("square2").mapToScene(QPointF(100, 30)).toPoint()
    image = layersDemo.window.grabWindow()
    assert image.pixelColor(position).name() == layers.COLORS[2]


def testHiddenLayerIsNotShown(layersDemo):
    layersDemo.click("visibleBox1", 14)
    assert not layersDemo.find("square1").isVisible()
    assert layersDemo.find("square0").isVisible()


def isOpen(demo, dialog):
    QTest.qWait(300)  # The dialogs open and close with an animation.
    return demo.window.findChild(QObject, dialog).property("visible")


@pytest.mark.parametrize("button, dialog", [
    ("errorButton", "errorDialog"), ("blockButton", "blockedDialog")])
def testComponentsDemoOpensTheDialogs(qmlWarnings, button, dialog):
    demo = openDemo("Components.qml")
    demo.window.setHeight(2000)
    QTest.qWait(100)
    demo.click(button)
    assert isOpen(demo, dialog)


def testBlockedWindowStaysBlockedWhenTheUserCancelsItsClosing(qmlWarnings):
    demo = openDemo("Components.qml")
    demo.window.setHeight(2000)
    QTest.qWait(100)
    demo.click("unsavedBox")
    demo.click("blockButton")
    demo.window.findChild(QObject, "closeButton").clicked.emit()
    assert isOpen(demo, "unsavedDialog")
    demo.window.findChild(QObject, "unsavedDialog").reject()
    assert not isOpen(demo, "unsavedDialog") and isOpen(demo, "blockedDialog")
