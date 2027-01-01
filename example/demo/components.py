"""Demo that shows every component of the library. The interface is in Components.qml."""
import sys

from demo.run import runDemo
from mrUiLibrary import Bookmarks

if __name__ == "__main__":
    sys.exit(runDemo("Components.qml", lambda session: {"bookmarks": Bookmarks("uiDemo")}))
