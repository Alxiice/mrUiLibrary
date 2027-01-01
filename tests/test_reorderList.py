"""Tests of the list that is reordered by dragging."""
import pytest
from PySide6.QtCore import QObject, QPoint, QPointF, Qt
from PySide6.QtGui import QWheelEvent
from PySide6.QtTest import QTest


@pytest.fixture
def window(openQml):
    """A list of 8 rows of 20 pixels, that shows 5 of them. The title says what was moved."""
    window = openQml("import QtQuick\nimport MrUiLibrary\nEditorWindow {\nid: root\n"
                     "property int taps: 0\n"
                     "ReorderList { objectName: 'list'; width: 100; height: 100; model: 8\n"
                     "onMoved: (from, to) => root.title += `${from}>${to} `\n"
                     "delegate: ReorderRow { objectName: `row${index}`; height: 20\n"
                     "TapHandler { onTapped: root.taps++ } } } }")
    window.setTitle("")
    window.grabWindow()  # Places the items.
    yield window


def drag(window, start, end, isReleased=True):
    """Drag from a height to another one, in small moves like a mouse."""
    QTest.mousePress(window, Qt.LeftButton, pos=QPoint(50, start))
    for step in range(1, 11):
        QTest.mouseMove(window, QPoint(50, start + (end - start) * step // 10))
    if isReleased:
        QTest.mouseRelease(window, Qt.LeftButton, pos=QPoint(50, end))


@pytest.mark.parametrize("start, end, expected", [
    (10, 55, "0>2 "),   # Down, between the rows 2 and 3.
    (70, 25, "3>1 "),   # Up, between the rows 0 and 1.
    (70, -40, "3>0 "),  # Above the list.
    (30, 45, ""),       # Between the row and the next one: it does not move.
])
def testRowIsMovedToTheLine(window, start, end, expected):
    drag(window, start, end)
    assert window.title() == expected


def findRow(window, index):
    content = window.findChild(QObject, "list").property("contentItem")
    return next(item for item in content.childItems() if item.objectName() == f"row{index}")


def getShownHeight(window, index):
    """Return where a row is on the screen, with its slide."""
    return findRow(window, index).mapToScene(QPointF(0, 0)).y()


def waitForSlides():
    QTest.qWait(200)


def testOtherRowsMakeRoomForTheDraggedOne(window):
    drag(window, 10, 55, isReleased=False)
    waitForSlides()
    assert [getShownHeight(window, row) for row in range(4)] == [45, 0, 20, 60]
    QTest.mouseMove(window, QPoint(50, 15))
    waitForSlides()
    assert [getShownHeight(window, row) for row in range(4)] == [5, 20, 40, 60]
    QTest.mouseMove(window, QPoint(50, -50))
    assert getShownHeight(window, 0) == 0  # It stays in the list.
    QTest.mouseRelease(window, Qt.LeftButton, pos=QPoint(50, 15))
    assert window.title() == ""


def testDroppedRowSlidesToItsPlace(window):
    drag(window, 10, 55)
    # The backend has given the content of the dragged row to the row 2. The others are in place.
    assert 40 < getShownHeight(window, 2) <= 45
    assert [getShownHeight(window, row) for row in (0, 1, 3)] == [0, 20, 60]
    waitForSlides()
    assert getShownHeight(window, 2) == 40


def testMoveWithoutADragIsAnimated(window):
    window.findChild(QObject, "list").animateMove(0, 2)
    heights = [getShownHeight(window, row) for row in range(4)]
    assert 0 <= heights[2] < 40 and 0 < heights[0] <= 20 and 20 < heights[1] <= 40
    waitForSlides()
    assert [getShownHeight(window, row) for row in range(4)] == [0, 20, 40, 60]


@pytest.mark.parametrize("model", ["rowCount", "Array.from({ length: rowCount })"])
def testSelectedRowStaysWhenTheRowsChange(openQml, model):
    window = openQml("import QtQuick\nimport MrUiLibrary\nEditorWindow {\n"
                     "property int rowCount: 8\n"
                     "ReorderList { objectName: 'list'; width: 100; height: 100\n"
                     "selectedIndex: 6\n"
                     f"model: {model}; delegate: ReorderRow {{ objectName: `row${{index}}`\n"
                     "height: 20 } } }")
    window.grabWindow()
    rows = window.findChild(QObject, "list")
    assert rows.property("contentY") == 40  # The selected row is visible.
    for count in (9, 7):
        window.setProperty("rowCount", count)
        window.grabWindow()
        assert rows.property("currentIndex") == 6
        assert findRow(window, 6).property("isSelected")
        assert rows.property("contentY") == 40


def scrollToTheEnd(app, window, button=Qt.NoButton):
    position = QPointF(50, 50)
    app.sendEvent(window, QWheelEvent(
        position, window.mapToGlobal(position), QPoint(), QPoint(0, -1200), button,
        Qt.NoModifier, Qt.NoScrollPhase, False))
    QTest.qWait(500)  # The list scrolls smoothly.


def testScrolledListMovesTheRightRow(app, window):
    scrollToTheEnd(app, window)
    # The wheel still scrolls: the last 5 rows are visible.
    assert window.findChild(QObject, "list").property("contentY") == 60
    drag(window, 10, 150)
    assert window.title() == "3>7 "


def testWheelDuringADragMovesTheTarget(app, window):
    drag(window, 10, 55, isReleased=False)
    scrollToTheEnd(app, window, Qt.LeftButton)
    # The dragged row is not visible any more, but an outline shows where it will go.
    assert window.grabWindow().pixelColor(50, 40).name() == "#8a8d91"
    QTest.mouseRelease(window, Qt.LeftButton, pos=QPoint(50, 55))
    assert window.title() == "0>5 "


def testDragStopsWhenARowIsAdded(window):
    drag(window, 10, 55, isReleased=False)
    window.findChild(QObject, "list").setProperty("model", 9)
    QTest.mouseRelease(window, Qt.LeftButton, pos=QPoint(50, 55))
    assert window.title() == ""


def testRowsCanStartAnywhere(openQml):
    # The list moves its first row away from 0 when a row is added above the visible ones.
    window = openQml("import QtQuick\nimport MrUiLibrary\nEditorWindow {\nid: root\n"
                     "function insert() { rows.insert(0, { size: 20 }) }\n"
                     "ListModel { id: rows; Component.onCompleted: {\n"
                     "for (let i = 0; i < 30; i++) append({ size: 20 }) } }\n"
                     "ReorderList { id: list; objectName: 'list'; width: 100; height: 100\n"
                     "model: rows; onMoved: (from, to) => root.title = `${from}>${to}`\n"
                     "delegate: ReorderRow { required property int size; height: size }"
                     "} }")
    window.grabWindow()
    rows = window.findChild(QObject, "list")
    rows.setProperty("contentY", 200)
    QTest.qWait(50)
    window.insert()
    QTest.qWait(50)
    assert rows.property("originY") == -20
    drag(window, 10, 55)
    assert window.title() == "11>13"


def testArrowKeysDoNotChangeTheCurrentRow(window):
    window.requestActivate()
    assert QTest.qWaitForWindowActive(window)
    rows = window.findChild(QObject, "list")
    rows.forceActiveFocus()
    QTest.keyClick(window, Qt.Key_Down)
    assert rows.property("currentIndex") == -1


def testClickIsForTheRow(window):
    QTest.mouseClick(window, Qt.LeftButton, pos=QPoint(50, 30))
    assert window.property("taps") == 1 and window.title() == ""
