"""Fixtures to test the windows of a plugin, without showing them.

The conftest.py of the plugin imports the ones it needs.
"""
import os
from collections.abc import Callable, Iterator
from typing import Any

import pytest
from PySide6.QtCore import QCoreApplication, qInstallMessageHandler
from PySide6.QtGui import QGuiApplication

# The tests do not open windows on the screen, and do not need a graphics card.
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_BACKEND", "software")


@pytest.fixture(scope="session")
def app() -> QCoreApplication:
    """The Qt application that the windows need."""
    return QGuiApplication.instance() or QGuiApplication([])


@pytest.fixture
def qmlWarnings(app) -> Iterator[list[str]]:
    """Fail the test if QML reports an error, which is only a warning for Qt."""
    warnings: list[str] = []
    qInstallMessageHandler(lambda kind, context, message: warnings.append(message))
    yield warnings
    qInstallMessageHandler(None)
    # The others come from the platform of the tests, which has no fonts for example.
    errors = [text for text in warnings if ".qml" in text or "QQuick" in text]
    assert not errors, "\n".join(errors)


@pytest.fixture
def openQml(qmlWarnings, tmp_path) -> Iterator[Callable[..., Any]]:
    """Return a function that opens the window described by a QML text."""
    from .window import openWindow
    engines = []  # The windows are open while their engines exist.

    def openText(text: str, **properties: Any) -> Any:
        path = tmp_path / "Main.qml"
        path.write_text(text)
        engines.append(openWindow(path, **properties))
        return engines[-1].rootObjects()[0]

    yield openText
    engines.clear()  # Before the check of the warnings, to include those of the closing.
