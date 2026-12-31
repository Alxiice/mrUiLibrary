"""Settings and fixtures shared by the tests."""
import os
import sys
from pathlib import Path

import pytest

# The tests do not open windows on the screen, and do not need a graphics card.
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_BACKEND", "software")

# Python finds the library by the name of its folder, like in a plugin.
sys.path.insert(0, str(Path(__file__).parents[2]))
sys.path.insert(0, str(Path(__file__).parents[1] / "example"))


@pytest.fixture(scope="session")
def app():
    """The Qt application that the windows need."""
    from PySide6.QtGui import QGuiApplication
    return QGuiApplication.instance() or QGuiApplication([])


@pytest.fixture
def qmlWarnings(app):
    """Fail the test if QML reports an error, which is only a warning for Qt."""
    from PySide6.QtCore import qInstallMessageHandler
    warnings = []
    qInstallMessageHandler(lambda kind, context, message: warnings.append(message))
    yield warnings
    qInstallMessageHandler(None)
    # The others come from the platform of the tests, which has no fonts for example.
    assert [text for text in warnings if ".qml" in text or "QQuick" in text] == []


@pytest.fixture
def openQml(qmlWarnings, tmp_path):
    """Return a function that opens the window described by a QML text."""
    from mrUiLibrary import openWindow
    engines = []  # The windows are open while their engines exist.

    def openText(text, **properties):
        path = tmp_path / "Main.qml"
        path.write_text(text)
        engines.append(openWindow(path, **properties))
        return engines[-1].rootObjects()[0]

    yield openText
    engines.clear()  # Before the check of the warnings, to include those of the closing.
