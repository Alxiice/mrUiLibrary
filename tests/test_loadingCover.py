"""Tests of the cover that blocks a panel."""
import pytest
from PySide6.QtCore import QPoint, Qt
from PySide6.QtTest import QTest


@pytest.fixture
def window(openQml):
    """A panel with a button, next to another button. The title says which ones were clicked."""
    window = openQml("import QtQuick\nimport QtQuick.Controls\nimport MrUiLibrary\n"
                     "EditorWindow {\nid: root\n"
                     "property bool loading: false\nproperty bool allowed: true\n"
                     "Pane { width: 200; height: 200; padding: 0; enabled: root.allowed\n"
                     "BarButton { text: 'in'; description: ''; shortcut: 'I'\n"
                     "onClicked: root.title += 'in ' }\n"
                     "LoadingCover { running: root.loading; text: 'Loading' } }\n"
                     "BarButton { x: 200; text: 'out'; description: ''; shortcut: 'O'\n"
                     "onClicked: root.title += 'out ' } }")
    window.setTitle("")
    window.requestActivate()
    assert QTest.qWaitForWindowActive(window)
    yield window


def useButtons(window):
    """Click both buttons, then press their shortcuts. Return what they did."""
    window.setTitle("")
    for x in (10, 210):
        QTest.mouseClick(window, Qt.LeftButton, pos=QPoint(x, 10))
    for key in (Qt.Key_I, Qt.Key_O):
        QTest.keyClick(window, key)
    return window.title()


def testOnlyThePanelIsBlocked(window):
    assert useButtons(window) == "in out in out "
    window.setProperty("loading", True)
    assert useButtons(window) == "out out "
    window.setProperty("loading", False)
    assert useButtons(window) == "in out in out "


def testToolPanelIsBlockedAndKeepsItsLayout(openQml):
    window = openQml("import QtQuick\nimport MrUiLibrary\nEditorWindow {\n"
                     "property bool loading: false\nproperty bool allShown: true\n"
                     "title: `${second.y} ${second.enabled}`\n"
                     "ToolPanel { id: tools\n"
                     "BarButton { text: 'a'; description: ''; visible: allShown }\n"
                     "BarButton { id: second; text: 'b'; description: '' }\n"
                     "LoadingCover { parent: tools; running: loading } } }")
    window.grabWindow()
    assert window.title() == "32 true"
    window.setProperty("loading", True)
    window.setProperty("allShown", False)
    window.grabWindow()
    assert window.title() == "0 false"
    window.setProperty("loading", False)
    window.setProperty("allShown", True)
    window.grabWindow()
    assert window.title() == "32 true"


def testPanelKeepsItsOwnRules(window):
    window.setProperty("loading", True)
    window.setProperty("allowed", False)
    window.setProperty("loading", False)
    assert useButtons(window) == "out out "
