"""Tests of the view of an image."""
import pytest
from PySide6.QtCore import QObject, QPoint, QPointF, QSizeF, Qt
from PySide6.QtGui import QWheelEvent
from PySide6.QtTest import QTest


@pytest.fixture
def window(openQml):
    """A view of 400 x 400 with an image of 200 x 100. Its title says what it shows."""
    window = openQml("import QtQuick\nimport MrUiLibrary\nEditorWindow {\nid: root\n"
                     "property int clicks: 0\n"
                     "function fit() { view.fit() }\n"
                     "title: `${view.zoom} ${view.offset.x},${view.offset.y} "
                     "${view.hovered ? [view.pixel.x, view.pixel.y] : 'outside'}`\n"
                     "ImageView { id: view; objectName: 'view'; width: 400; height: 400\n"
                     "imageSize: '200x100'\n"
                     "Rectangle { width: 20; height: 20\n"
                     "TapHandler { onTapped: root.clicks++ } } } }")
    window.grabWindow()  # Places the items.
    QTest.mouseMove(window, QPoint(1, 1))  # Qt ignores the position of the first move.
    yield window


def scroll(app, window, steps, x, y):
    position = QPointF(x, y)
    app.sendEvent(window, QWheelEvent(
        position, window.mapToGlobal(position), QPoint(), QPoint(0, 120 * steps), Qt.NoButton,
        Qt.NoModifier, Qt.NoScrollPhase, False))


def drag(window, button, *points):
    QTest.mousePress(window, button, pos=QPoint(*points[0]))
    for point in points[1:]:
        QTest.mouseMove(window, QPoint(*point))
    QTest.mouseRelease(window, button, pos=QPoint(*points[-1]))


def testImageIsFittedInTheView(window):
    assert window.title().startswith("2 0,100 ")
    window.findChild(QObject, "view").setProperty("height", 100)
    assert window.title().startswith("1 100,0 ")


def testPixelUnderTheMouseIsGiven(window):
    QTest.mouseMove(window, QPoint(41, 121))
    assert window.title() == "2 0,100 20,10"
    QTest.mouseMove(window, QPoint(41, 99))
    assert window.title() == "2 0,100 outside"


@pytest.mark.parametrize("tool", [
    "DragHandler { target: null }", "MouseArea { anchors.fill: parent }"])
def testPixelIsGivenWhileAToolDrags(openQml, tool):
    window = openQml("import QtQuick\nimport MrUiLibrary\nEditorWindow {\n"
                     "title: `${view.pixel.x},${view.pixel.y}`\n"
                     "ImageView { id: view; width: 400; height: 400; imageSize: '200x200'\n"
                     f"Item {{ anchors.fill: parent; {tool} }} }} }}")
    window.grabWindow()  # Places the items.
    drag(window, Qt.LeftButton, (50, 50), (100, 100), (150, 150), (201, 301))
    assert window.title() == "100,150"


def testWheelZoomsAroundTheMouse(app, window):
    QTest.mouseMove(window, QPoint(100, 200))
    scroll(app, window, 1, 100, 200)
    assert window.title() == "2.5 -25,75 50,50"  # The same pixel is under the mouse.
    scroll(app, window, -1, 100, 200)
    assert window.title() == "2 0,100 50,50"


def testZoomOfATinyImageDoesNotGoBack(app, window):
    window.findChild(QObject, "view").setProperty("imageSize", QSizeF(4, 4))
    scroll(app, window, 1, 200, 200)
    assert window.title().startswith("100 0,0 ")
    scroll(app, window, -1, 200, 200)
    assert window.title().startswith("80 ")


def testMiddleButtonPansUntilTheImageIsFittedAgain(window):
    drag(window, Qt.MiddleButton, (100, 200), (110, 200), (150, 220))
    assert window.title() == "2 50,120 50,50"
    window.findChild(QObject, "view").setProperty("width", 200)
    assert window.title().startswith("2 50,120 ")
    window.fit()
    assert window.title().startswith("1 0,150 ")


def testLeftButtonIsForTheItemsOfTheImage(window):
    drag(window, Qt.LeftButton, (300, 200), (350, 250))
    assert window.title().startswith("2 0,100 ")
    QTest.mouseClick(window, Qt.LeftButton, pos=QPoint(39, 139))
    QTest.mouseClick(window, Qt.LeftButton, pos=QPoint(41, 139))
    assert window.property("clicks") == 1


def testClickOnAnItemTakesTheKeyboard(openQml):
    window = openQml("import QtQuick\nimport MrUiLibrary\nEditorWindow {\nid: root\n"
                     "property int clicks: 0\ntitle: view.activeFocus\n"
                     "ImageView { id: view; width: 400; height: 400; imageSize: '200x100'\n"
                     "MouseArea { width: 200; height: 100; onClicked: root.clicks++ } } }")
    window.grabWindow()
    assert window.title() == "false"
    QTest.mouseClick(window, Qt.LeftButton, pos=QPoint(200, 200))
    assert (window.title(), window.property("clicks")) == ("true", 1)


def testViewWaitsForAnImage(app, openQml):
    window = openQml("import QtQuick\nimport MrUiLibrary\nEditorWindow {\n"
                     "title: view.zoom\n"
                     "ImageView { id: view; objectName: 'view'; width: 400; height: 400\n"
                     "imageSize: '0x0' } }")
    assert window.title() == "1"
    scroll(app, window, 1, 50, 50)  # Must not prevent the image from being fitted.
    window.findChild(QObject, "view").setProperty("imageSize", QSizeF(640, 100))
    assert float(window.title()) == pytest.approx(400 / 640)
