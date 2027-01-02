"""Opening of the windows."""
from pathlib import Path
from typing import Any

from PySide6.QtCore import QCoreApplication, Qt
from PySide6.QtGui import QWindow
from PySide6.QtQml import QQmlApplicationEngine, QQmlError
from PySide6.QtQuickControls2 import QQuickStyle

QML_FOLDER = Path(__file__).parent / "qml"


def createEngine() -> QQmlApplicationEngine:
    """Return a Qt engine that finds the components of the library, for `loadWindow`.

    A plugin can add what it needs to the engine first, such as an image provider.
    """
    if QQuickStyle.name() != "Fusion":  # Qt accepts a style only before the first window.
        QQuickStyle.setStyle("Fusion")
    engine = QQmlApplicationEngine()
    engine.addImportPath(QML_FOLDER)
    return engine


def loadWindow(engine: QQmlApplicationEngine, mainFile: str | Path, **properties: Any) -> None:
    """Open the window that a QML file describes. The properties are given to this window.

    The window stays open as long as the engine exists.
    """
    engine.setInitialProperties(properties)
    # Qt does not own the objects in the properties, and Python would delete them too early. This
    # function keeps them until the engine is destroyed, after the window.
    engine.destroyed.connect(lambda: properties.clear())
    errors: list[QQmlError] = []
    engine.warnings.connect(errors.extend)
    engine.load(mainFile)
    engine.warnings.disconnect(errors.extend)  # The list would grow as long as the window is open.
    if not engine.rootObjects():
        details = "\n".join(error.toString() for error in errors)
        raise RuntimeError(f"Cannot open '{mainFile}'.\n{details}")
    # Otherwise, Python could delete the objects of the properties before the window.
    application: Any = QCoreApplication.instance()
    application.aboutToQuit.connect(engine.deleteLater)


def openWindow(mainFile: str | Path, **properties: Any) -> QQmlApplicationEngine:
    """Open the window that a QML file describes, and return its engine. See `loadWindow`.

    The file can use the components of the library with `import MrUiLibrary`.
    """
    engine = createEngine()
    loadWindow(engine, mainFile, **properties)
    return engine


def bringForward(window: QWindow) -> None:
    """Show the window above the others."""
    window.setWindowStates(window.windowStates() & ~Qt.WindowState.WindowMinimized)
    window.raise_()
    window.requestActivate()
