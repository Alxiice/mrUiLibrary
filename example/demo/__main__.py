"""Open the demo: python -m demo [name of the node]"""
import sys
from pathlib import Path

from PySide6.QtGui import QGuiApplication

from demo.backend import Backend
from mrUiLibrary import openWindow

MAIN_FILE = Path(__file__).parent / "Main.qml"


def main():
    """Open the window until the user closes it."""
    app = QGuiApplication(sys.argv)
    nodeLabel = sys.argv[1] if len(sys.argv) > 1 else "No node"
    # The window is open while the engine exists.
    engine = openWindow(MAIN_FILE, nodeLabel=nodeLabel, backend=Backend())  # noqa: F841
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
