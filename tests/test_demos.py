"""Tests of the demos, except the square, which the other tests use."""
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest

from demoWindow import DemoWindow
from mrUiLibrary.window import QML_FOLDER


def openDemo(mainFile, Backend=None):
    demo = DemoWindow(mainFile=mainFile, Backend=Backend)
    demo.window.grabWindow()  # Places the items.
    return demo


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
