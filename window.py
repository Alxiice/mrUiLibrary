"""Opening of the windows."""
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuickControls2 import QQuickStyle

QML_FOLDER = Path(__file__).parent / "qml"


def openWindow(mainFile, **properties):
    """Open the window that a QML file describes. The properties are given to this window.

    The file can use the components of the library with `import MrUiLibrary`. The window stays
    open as long as the returned engine exists.
    """
    if QQuickStyle.name() != "Fusion":  # Qt accepts a style only before the first window.
        QQuickStyle.setStyle("Fusion")
    engine = QQmlApplicationEngine()
    engine.addImportPath(QML_FOLDER)
    engine.setInitialProperties(properties)
    # Qt does not own the objects in the properties, and Python would delete them too early. This
    # function keeps them until the engine is destroyed, after the window.
    engine.destroyed.connect(lambda: properties.clear())
    errors = []
    engine.warnings.connect(errors.extend)
    engine.load(mainFile)
    if not engine.rootObjects():
        details = "\n".join(error.toString() for error in errors)
        raise RuntimeError(f"Cannot open '{mainFile}'.\n{details}")
    return engine


def bringForward(window):
    """Show the window above the others."""
    window.setWindowStates(window.windowStates() & ~Qt.WindowMinimized)
    window.raise_()
    window.requestActivate()
