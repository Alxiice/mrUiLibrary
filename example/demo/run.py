"""Opening of a demo, in its own process."""
import sys
from pathlib import Path

from PySide6.QtGui import QGuiApplication

from mrUiLibrary import openWindow

DEMO_FOLDER = Path(__file__).parent


def runDemo(mainFile, Backend=None):
    """Open the window of a QML file until the user closes it, with its backend if it has one.

    The command can give the name of the node, as in: python -m demo.square UiDemo_1
    """
    app = QGuiApplication(sys.argv)
    properties = {"nodeLabel": sys.argv[1] if len(sys.argv) > 1 else "No node"}
    if Backend:
        properties["backend"] = Backend()
    # The window is open while the engine exists.
    engine = openWindow(DEMO_FOLDER / mainFile, **properties)  # noqa: F841
    return app.exec()
