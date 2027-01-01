"""Opening of a demo, in its own process."""
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

from PySide6.QtGui import QGuiApplication
from PySide6.QtQuick import QQuickImageProvider

from mrUiLibrary import Session, bringForward, createEngine, loadWindow

DEMO_FOLDER = Path(__file__).parent


def runDemo(mainFile: str,
            makeProperties: Callable[[Session], dict[str, Any]] = lambda session: {},
            imageProviders: dict[str, QQuickImageProvider] | None = None) -> int | str:
    """Open the window of a QML file until the user closes it. Return the error, if any.

    Meshroom gives the name of its server to the command. Without it, the demo works alone.
    makeProperties: function that returns the properties of the window, from the session.
    imageProviders: what gives the images made in Python to the window, by name.
    """
    app = QGuiApplication(sys.argv)
    try:
        session = Session(*sys.argv[1:])
        properties = makeProperties(session)
    except (OSError, ValueError) as error:
        return str(error)
    engine = createEngine()
    for name, provider in (imageProviders or {}).items():
        engine.addImageProvider(name, provider)
    loadWindow(engine, DEMO_FOLDER / mainFile, nodeLabel=session.nodeLabel, **properties)
    session.shown.connect(lambda: bringForward(engine.rootObjects()[0]))
    return app.exec()
