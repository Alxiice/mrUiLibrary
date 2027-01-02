"""Tests of the demos, except the square, which the other tests use."""
import json
import sys
import threading
from dataclasses import replace

import pytest
from PySide6.QtCore import QObject, QPoint, QPointF, Qt
from PySide6.QtGui import QColor, QGuiApplication, QImage
from PySide6.QtTest import QTest

from demo import layers, paint, painting
from demoWindow import DemoWindow
from fakeChannel import openSession, receive
from mrUiLibrary import ErrorCatcher
from mrUiLibrary.window import QML_FOLDER
from test_backgroundTask import waitForEnd


def openDemo(mainFile, **properties):
    demo = DemoWindow(mainFile=mainFile, **properties)
    demo.window.grabWindow()  # Places the items.
    return demo


@pytest.fixture
def layersDemo(qmlWarnings, monkeypatch):
    """The demo of the layers, on a new node."""
    for module in (sys, threading):
        monkeypatch.setattr(module, "excepthook", module.excepthook)  # Put back after the test.
    session = openSession(label="UiDemo_1", inputs={"background": "#203040"})
    demo = openDemo("Layers.qml", backend=layers.Backend(session), session=session,
                    errors=ErrorCatcher())
    demo.session = session
    yield demo


def answer(demo, kind="saved", **values):
    """Answer like Meshroom to a save, once the editor has sent it."""
    waitForEnd(demo.session._task)
    receive(demo.session, kind, **values)


def names(demo):
    return [layer["name"] for layer in demo.backend.layers]


def openPaint(data="", files={}):
    """Open the demo that paints, on a node with this text and these files."""
    session = openSession(data, dataNames=["images", "strokes"])
    for name, content in files.items():
        receive(session, "file", content, name=name)
    provider = paint.PaintingProvider()
    demo = openDemo("Paint.qml", backend=paint.Backend(session, provider), session=session,
                    imageProviders={"painting": provider})
    demo.session = session
    demo.getImage = lambda: provider.image
    demo.getColor = lambda x, y: provider.image.pixelColor(x, y).name()
    return demo


def testPaintingIsKeptInTheNode(qmlWarnings):
    demo = openPaint()
    blank = demo.getColor(100, 100)
    view = demo.find("painting")
    start, end = (view.mapToScene(QPointF(x, 100)).toPoint() for x in (60, 200))
    QTest.mousePress(demo.window, Qt.LeftButton, pos=start)
    QTest.mouseMove(demo.window, end)
    QTest.mouseRelease(demo.window, Qt.LeftButton, pos=end)
    assert demo.getColor(100, 100) == "#2a82da" and demo.session.isUnsaved
    assert demo.backend.undoStack.count() == 1
    demo.click("saveButton")
    answer(demo)
    files = {values["name"]: data for kind, values, data in demo.session.sent if kind == "file"}
    names = json.loads(demo.session.data)
    assert list(files) == [names["image"], *names["strokes"]] and len(names["strokes"]) == 1
    assert not demo.session.isUnsaved
    image = demo.getImage()
    demo.backend.undoStack.undo()
    assert demo.getColor(100, 100) == blank
    again = openPaint(demo.session.data, files)
    assert again.getImage() == image and not again.session.isUnsaved


def testStrokesBecomeTheImageWhenThereAreTooMany(monkeypatch):
    monkeypatch.setattr(painting, "MAX_STROKES", 2)
    files = {}

    def writeData(attributeName, content, extension):
        name = f"{attributeName}/{hash(content)}{extension}"
        files[name] = content
        return name

    work = painting.makeBlank()
    strokeCounts = []
    for x in (100, 200, 300, 400):
        image = QImage(work.image)
        painting.drawLine(image, "red", QPointF(x, 100), QPointF(x, 100))
        work = painting.addStroke(replace(work, image=image), painting.Stroke("red", ((x, 100),)))
        text = painting.toJson(work, writeData)
        strokeCounts.append(len(json.loads(text)["strokes"]))
        again = painting.fromJson(text, files.get).image
        assert again == work.image and again.pixelColor(x, 100).name() == "#ff0000"
    assert strokeCounts == [1, 2, 0, 1]


def testComponentsDemoShowsEveryComponent(qmlWarnings):
    demo = openDemo("Components.qml")
    lines = (QML_FOLDER / "MrUiLibrary" / "qmldir").read_text().splitlines()
    components = [line.split()[-3] for line in lines if line.endswith(".qml")]
    assert "BarButton" in components
    components.remove("ReorderRow")  # The example of ReorderList shows it.
    for name in components:
        assert demo.find(f"{name}Example").height() > 0


def testComponentsDemoSaysWhatAComponentDid(qmlWarnings):
    demo = openDemo("Components.qml")
    demo.click("textBox")
    QTest.qWait(1)
    demo.click("BarExample", 1, 1)  # Gives the keyboard back.
    demo.press("b")
    assert demo.find("lastAction").property("text") == "BarButton: clicked"


@pytest.mark.parametrize("name", ["slider0.5", "slider0"])
def testSliderAloneKeepsItsValueAfterAClickOnItsHandle(qmlWarnings, name):
    demo = openDemo("Components.qml")
    slider = demo.find(name)
    handle = slider.property("handle")
    demo.click(name, handle.x() + 10, handle.y() + 6)
    assert slider.property("value") == 0.7
    assert "BarSlider" not in demo.find("lastAction").property("text")
    demo.click(name, slider.width() / 4)  # Elsewhere, the value changes.
    assert slider.property("value") < 0.4
    assert "BarSlider" in demo.find("lastAction").property("text")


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


def testOnlyThePanelIsBlockedWhileALayerLoads(layersDemo, monkeypatch):
    monkeypatch.setattr(layers.time, "sleep", lambda duration: mayEnd.wait(5))
    mayEnd = threading.Event()
    layersDemo.click("loadButton")
    assert not layersDemo.find("loadButton").property("enabled")
    layersDemo.click("newButton")
    layersDemo.press(Qt.Key_N)
    assert names(layersDemo) == ["Front", "Middle", "Back"]
    layersDemo.click("square1", 150, 150)
    assert layersDemo.backend.selected == 1
    mayEnd.set()
    while layersDemo.backend.task.isRunning:
        QTest.qWait(1)
    assert names(layersDemo) == ["Loaded", "Front", "Middle", "Back"]
    layersDemo.click("newButton")
    assert names(layersDemo) == ["Layer 1", "Loaded", "Front", "Middle", "Back"]


def testClickInTheHistoryGoesToAnyStep(layersDemo):
    layersDemo.click("newButton")
    layersDemo.click("downButton")
    layersDemo.click("visibleButton1", 14)
    layersDemo.backend.rename("Sky")
    layersDemo.backend.setColor("#123456")
    layersDemo.backend.setOpacity(0.5)
    layersDemo.click("deleteButton")
    layersDemo.click("historyButton")
    layersDemo.window.grabWindow()  # Places the rows.
    rows = [layersDemo.find(f"step{index}") for index in range(8)]
    assert [row.property("modelData") for row in rows] == [
        "Open the editor", "Layer 1: add", "Layer 1: move down", "Layer 1: hide",
        "Layer 1: rename to Sky", "Sky: color", "Sky: opacity", "Sky: delete"]
    layersDemo.click("step1", 100)
    assert names(layersDemo) == ["Layer 1", "Front", "Middle", "Back"]
    layersDemo.click("step4", 100)  # Forward, to a step that was undone.
    assert names(layersDemo) == ["Front", "Sky", "Middle", "Back"]
    layersDemo.click("nameBox")
    layersDemo.click("step0", 100)  # Takes the keyboard back from the box.
    layersDemo.press("n")
    assert layersDemo.backend.undoStack.stepNames == ["Open the editor", "Layer 1: add"]
    layersDemo.click("historyButton")
    with pytest.raises(LookupError):
        layersDemo.find("historyPanel")


def testLongHistoryShowsTheCurrentStep(layersDemo):
    def isShown(step):
        """Return whether the row of a step is in the visible part of the list."""
        QTest.qWait(50)  # The list follows its height a moment later.
        history = layersDemo.find("historyList")
        y = layersDemo.find(f"step{step}").y() - history.property("contentY")
        return 0 <= y <= history.height() - 26

    for _ in range(50):
        layersDemo.backend.addLayer()
    layersDemo.click("historyButton")
    assert isShown(50)
    layersDemo.backend.undoStack.setIndex(0)
    assert isShown(0)
    layersDemo.backend.undoStack.setIndex(25)
    position = layersDemo.find("historyList").property("contentY")
    layersDemo.backend.undoStack.undo()
    assert isShown(24) and layersDemo.find("historyList").property("contentY") == position


def testLayerIsMovedByDraggingItsRow(layersDemo):
    row = layersDemo.find("row0")
    start = row.mapToScene(QPointF(100, 10)).toPoint()
    QTest.mousePress(layersDemo.window, Qt.LeftButton, pos=start)
    for y in range(0, 80, 5):
        QTest.mouseMove(layersDemo.window, start + QPoint(0, y))
    QTest.mouseRelease(layersDemo.window, Qt.LeftButton, pos=start + QPoint(0, 75))
    assert names(layersDemo) == ["Middle", "Back", "Front"]
    assert layersDemo.backend.selected == 2  # The same layer.
    layersDemo.press(Qt.Key_Z, Qt.ControlModifier)
    assert names(layersDemo) == ["Front", "Middle", "Back"]


def testSelectedLayerIsShownInTheList(layersDemo):
    def getColor(row):
        """Return the color of a row on the screen, outside of its text."""
        QTest.qWait(200)  # The rows slide.
        point = layersDemo.find(f"row{row}").mapToScene(QPointF(200, 4)).toPoint()
        return layersDemo.window.grabWindow().pixelColor(point).name()

    layersDemo.click("row1", 100)
    assert getColor(1) == "#2a4a6b" != getColor(0)
    layersDemo.click("upButton")
    assert getColor(0) == "#2a4a6b" != getColor(1)
    for _ in range(3):
        layersDemo.click("deleteButton")
    assert names(layersDemo) == []


def testLayerIsMovedByDraggingItsEye(layersDemo):
    layersDemo.backend.select(1)
    start = layersDemo.find("visibleButton0").mapToScene(QPointF(10, 10)).toPoint()
    QTest.mousePress(layersDemo.window, Qt.LeftButton, pos=start)
    for y in range(0, 80, 5):
        QTest.mouseMove(layersDemo.window, start + QPoint(0, y))
    QTest.mouseRelease(layersDemo.window, Qt.LeftButton, pos=start + QPoint(0, 75))
    assert names(layersDemo) == ["Middle", "Back", "Front"]


def testLayersCanAllBeDeleted(layersDemo):
    for _ in range(4):
        layersDemo.press(Qt.Key_Delete)
    assert (names(layersDemo), layersDemo.backend.selected) == ([], -1)
    assert not layersDemo.find("nameBox").property("enabled")
    layersDemo.press(Qt.Key_Z, Qt.ControlModifier)
    assert (names(layersDemo), layersDemo.backend.selected) == (["Back"], 0)


def testDraggedSliderIsOneUndoStep(layersDemo):
    slider = layersDemo.find("OpacitySlider")

    def position(ratio):
        return slider.mapToScene(QPointF(slider.width() * ratio, 10)).toPoint()

    QTest.mousePress(layersDemo.window, Qt.LeftButton, pos=position(0.2))
    for ratio in (0.4, 0.5, 1):
        QTest.mouseMove(layersDemo.window, position(ratio))
    assert layersDemo.find("square0").property("opacity") == 1  # Shown before the release.
    assert not layersDemo.backend.undoStack.canUndo()
    QTest.mouseRelease(layersDemo.window, Qt.LeftButton, pos=position(1))
    assert layersDemo.backend.layers[0]["opacity"] == 1
    layersDemo.press(Qt.Key_Z, Qt.ControlModifier)
    assert slider.property("value") == pytest.approx(0.6)
    assert not layersDemo.backend.undoStack.canUndo()


def testChosenColorIsShownThenUndone(layersDemo):
    layersDemo.click("colorField")
    dialog = layersDemo.window.findChild(QObject, "colorDialog")
    dialog.setProperty("selectedColor", QColor("#123456"))
    assert layersDemo.find("square0").property("color").name() == "#123456"
    dialog.reject()
    assert layersDemo.find("square0").property("color").name() == layers.COLORS[1]
    layersDemo.click("colorField")
    dialog.setProperty("selectedColor", QColor("#123456"))
    dialog.accept()
    layersDemo.activate()
    layersDemo.press(Qt.Key_Z, Qt.ControlModifier)
    assert layersDemo.find("square0").property("color").name() == layers.COLORS[1]
    assert not layersDemo.backend.undoStack.canUndo()


def testShortcutsWaitWhileTheColorDialogIsOpen(layersDemo):
    layersDemo.click("newButton")
    layersDemo.click("colorField")
    dialog = layersDemo.window.findChild(QObject, "colorDialog")
    dialog.setProperty("selectedColor", QColor("#123456"))
    assert QGuiApplication.focusWindow() is layersDemo.window  # The dialog is inside.
    layersDemo.press(Qt.Key_Z, Qt.ControlModifier)
    layersDemo.press(Qt.Key_Delete)
    dialog.reject()
    assert names(layersDemo) == ["Layer 1", "Front", "Middle", "Back"]
    assert layersDemo.backend.layers[1]["color"] == layers.COLORS[1]
    layersDemo.activate()
    layersDemo.press(Qt.Key_Z, Qt.ControlModifier)
    assert names(layersDemo) == ["Front", "Middle", "Back"]


def testFirstLayerIsOnTop(layersDemo):
    # A place where the middle layer is over the back one, outside of the front one.
    position = layersDemo.find("square2").mapToScene(QPointF(100, 30)).toPoint()
    image = layersDemo.window.grabWindow()
    assert image.pixelColor(position).name() == layers.COLORS[2]


def testClickSelectsTheSquareOnTop(layersDemo):
    layersDemo.backend.select(2)
    layersDemo.click("nameBox")
    layersDemo.click("square0", 150, 150)  # The square 1 is below this point.
    assert layersDemo.backend.selected == 0
    assert not layersDemo.find("nameBox").hasActiveFocus()
    layersDemo.click("visibleButton0", 14)
    layersDemo.click("square0", 150, 150)
    assert layersDemo.backend.selected == 1  # A hidden square lets the click through.


def testHiddenLayerIsNotShown(layersDemo):
    layersDemo.click("visibleButton1", 14)
    assert not layersDemo.find("square1").isVisible()
    assert layersDemo.find("square0").isVisible()


def isOpen(demo, dialog):
    QTest.qWait(300)  # The dialogs open and close with an animation.
    return demo.window.findChild(QObject, dialog).property("visible")


def testInputOfTheNodeIsShown(layersDemo):
    canvas = layersDemo.find("canvas")
    assert canvas.property("color").name() == "#203040"


def testSaveGivesTheLayersToTheNode(layersDemo):
    status = layersDemo.find("saveStatus")
    layersDemo.click("newButton")
    assert status.property("text") == "Unsaved changes"
    layersDemo.press(Qt.Key_S, Qt.ControlModifier)
    assert status.property("text") == "Saving..."
    answer(layersDemo)
    assert status.property("text") == "Saved"
    saved = layers.fromJson(layersDemo.session.data)
    assert [layer.name for layer in saved] == ["Layer 1", "Front", "Middle", "Back"]


def testChangeDuringASaveIsUnsaved(layersDemo):
    layersDemo.click("newButton")
    layersDemo.click("saveButton")
    layersDemo.click("newButton")
    answer(layersDemo)
    assert layersDemo.find("saveStatus").property("text") == "Unsaved changes"
    layersDemo.click("undoButton")
    assert layersDemo.find("saveStatus").property("text") == "Saved"


def testUndoDuringASaveIsUnsaved(layersDemo):
    layersDemo.click("saveButton")
    answer(layersDemo)
    layersDemo.click("newButton")
    layersDemo.click("saveButton")
    assert not layersDemo.find("saveButton").property("enabled")
    layersDemo.click("undoButton")  # The layers that the node had before this save.
    answer(layersDemo)
    assert layersDemo.find("saveStatus").property("text") == "Unsaved changes"


def testDragIsUnsavedOnlyAtItsEnd(layersDemo):
    layersDemo.click("saveButton")
    answer(layersDemo)
    layersDemo.backend.previewOpacity(0.2)
    assert not layersDemo.session.isUnsaved
    layersDemo.backend.setOpacity(0.2)
    assert layersDemo.session.isUnsaved


def testRefusedSaveSaysWhy(layersDemo):
    layersDemo.click("newButton")
    layersDemo.click("saveButton")
    answer(layersDemo, "refused", reason="The node is computing.")
    text = layersDemo.find("saveStatus").property("text")
    assert text == "Not saved: The node is computing."
    assert layersDemo.session.isUnsaved


def testInvalidLayersAreRefused():
    for text in ("{", '[{"size": 1}]', "[1]"):
        with pytest.raises(ValueError):
            layers.fromJson(text)


def testFirstLayersAreUnsavedOnANewNode(layersDemo):
    status = layersDemo.find("saveStatus")
    assert status.property("text") == "Unsaved changes"
    layersDemo.click("saveButton")
    answer(layersDemo)
    assert status.property("text") == "Saved"


@pytest.mark.parametrize("button, message", [
    ("saveAndReloadButton", ("save", {"reload": True})), ("reloadButton", ("reload", {}))])
def testChangedNodeAsksWhetherToSaveTheWork(layersDemo, button, message):
    receive(layersDemo.session, "state", state="changed")
    assert isOpen(layersDemo, "blockedDialog")
    layersDemo.click(button)
    waitForEnd(layersDemo.session._task)
    (kind, values, _), = layersDemo.session.sent
    assert (kind, values) == message


def testBlockedWindowIgnoresTheKeysUntilItIsFree(layersDemo):
    receive(layersDemo.session, "state", state="changed")
    assert isOpen(layersDemo, "blockedDialog")
    layersDemo.press("n")
    assert len(names(layersDemo)) == 3
    receive(layersDemo.session, "state", state="same")
    assert not isOpen(layersDemo, "blockedDialog")
    layersDemo.press("n")
    assert len(names(layersDemo)) == 4


def testClosingAsksOnlyWithUnsavedChanges(layersDemo):
    layersDemo.click("newButton")
    layersDemo.window.close()
    assert layersDemo.window.isVisible() and isOpen(layersDemo, "unsavedDialog")
    dialog = layersDemo.window.findChild(QObject, "unsavedDialog")
    dialog.reject()
    assert layersDemo.window.isVisible() and not isOpen(layersDemo, "unsavedDialog")
    layersDemo.window.close()
    assert isOpen(layersDemo, "unsavedDialog")
    layersDemo.click("discardButton")
    assert not layersDemo.window.isVisible()


def testAlertStaysOpenAfterAClickOutside(layersDemo):
    layersDemo.click("newButton")
    layersDemo.window.close()
    assert isOpen(layersDemo, "unsavedDialog")
    QTest.mouseClick(layersDemo.window, Qt.LeftButton, pos=QPoint(20, 400))
    assert isOpen(layersDemo, "unsavedDialog")
    layersDemo.press(Qt.Key_Escape)
    assert not isOpen(layersDemo, "unsavedDialog")


def testAlertIsUsedWithTheKeyboard(layersDemo):
    layersDemo.window.close()
    assert isOpen(layersDemo, "unsavedDialog")
    layersDemo.press(Qt.Key_Tab)
    layersDemo.press(Qt.Key_Tab)
    assert layersDemo.find("cancelButton").hasActiveFocus()
    layersDemo.press(Qt.Key_Space)
    assert not isOpen(layersDemo, "unsavedDialog") and layersDemo.window.isVisible()


def testAlertHasTheColorOfItsLevel(qmlWarnings):
    demo = openDemo("Components.qml")
    demo.window.setHeight(3000)
    QTest.qWait(100)
    colors = set()
    for level in ("info", "warning", "error"):
        demo.click(f"{level}AlertButton")
        assert isOpen(demo, "alertDialog")
        colors.add(demo.find("levelIcon").property("color").name())
        demo.window.findChild(QObject, "alertDialog").close()
        assert not isOpen(demo, "alertDialog")
    assert len(colors) == 3


def testLongErrorScrolls(layersDemo):
    layersDemo.window.property("errors")._setMessage("line\n" * 100)
    assert isOpen(layersDemo, "errorDialog")
    dialog = layersDemo.window.findChild(QObject, "errorDialog")
    text = layersDemo.find("longDescription")
    assert dialog.property("height") < 400 and text.property("contentHeight") > 1000
    dialog.close()
    layersDemo.window.property("errors")._setMessage("line")
    assert isOpen(layersDemo, "errorDialog")
    assert text.height() == text.property("contentHeight") < 50  # No larger than its text.


def testSavedWindowClosesWithoutAsking(layersDemo):
    layersDemo.click("saveButton")
    answer(layersDemo)
    layersDemo.window.close()
    assert not layersDemo.window.isVisible()


def testErrorOfAClickIsShown(layersDemo, qmlWarnings, capsys):
    for _ in range(2):  # The same error shows again.
        layersDemo.click("failButton")
        assert isOpen(layersDemo, "errorDialog")
        layersDemo.window.findChild(QObject, "errorDialog").close()
        assert not isOpen(layersDemo, "errorDialog")
    assert "RuntimeError: This error is only a test." in capsys.readouterr().err
    qmlWarnings.clear()  # Qt also reports this error.


def testErrorOfAThreadIsShown(layersDemo, capsys):
    layersDemo.click("failInBackgroundButton")
    for thread in threading.enumerate():
        if thread is not threading.main_thread():
            thread.join(5)
    QTest.qWait(1)
    assert isOpen(layersDemo, "errorDialog")
    assert "RuntimeError: This error is only a test." in capsys.readouterr().err


@pytest.mark.parametrize("button, dialog", [
    ("errorButton", "errorDialog"), ("blockButton", "blockedDialog")])
def testComponentsDemoOpensTheDialogs(qmlWarnings, button, dialog):
    demo = openDemo("Components.qml")
    demo.window.setHeight(3000)
    QTest.qWait(100)
    demo.click(button)
    assert isOpen(demo, dialog)


def testBlockedWindowStaysBlockedWhenTheUserCancelsItsClosing(qmlWarnings):
    demo = openDemo("Components.qml")
    demo.window.setHeight(3000)
    QTest.qWait(100)
    demo.click("unsavedBox")
    demo.click("blockButton")
    demo.window.findChild(QObject, "closeButton").clicked.emit()
    assert isOpen(demo, "unsavedDialog")
    demo.window.findChild(QObject, "unsavedDialog").reject()
    assert not isOpen(demo, "unsavedDialog") and isOpen(demo, "blockedDialog")
