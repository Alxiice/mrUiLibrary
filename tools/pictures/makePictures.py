"""Make the screenshots of the documentation, in docs/images, with the windows of the demos.

    example/venv/Scripts/python tools/pictures/makePictures.py

The windows are never on the screen. Without a graphics card, Qt does not draw the shader of the
loading indicator, so its picture is not made here.
"""
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
IMAGES = ROOT / "docs" / "images"

os.environ["QT_QPA_PLATFORM"] = "offscreen"
os.environ["QT_QUICK_BACKEND"] = "software"
os.environ["QT_SCALE_FACTOR"] = "2"  # Sharp on a high resolution screen.
if sys.platform == "win32":  # Without a screen, Qt does not find the fonts of Windows.
    os.environ["QT_QPA_FONTDIR"] = str(Path(os.environ["WINDIR"], "Fonts"))
sys.path[:0] = [str(ROOT.parent), str(ROOT / "example"), str(ROOT / "tests")]

from PySide6.QtCore import QRectF  # noqa: E402
from PySide6.QtGui import QFont, QGuiApplication, QTransform  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402

from demo.layers import Backend  # noqa: E402
from demoWindow import DemoWindow  # noqa: E402
from fakeChannel import receive  # noqa: E402
from mrUiLibrary import ErrorCatcher, Session  # noqa: E402
from pageCode import writeCode  # noqa: E402

# Those that need a click or a shader are in the pictures of the windows, or have none.
COMPONENTS = ("StatusBar", "BarButton", "BarGroup", "BarSlider", "LevelControl", "SettingRow",
              "ColorField", "TextBox", "NumberBox", "PanelCheckBox", "PanelTitle", "ReorderList",
              "ImageView", "ToolPanel", "SaveStatus", "TaskProgress", "PathButton", "HistoryPanel",
              "Theme")


def savePicture(demo: DemoWindow, name: str, region: QRectF | None = None) -> None:
    """Save the window, or a part of it."""
    QTest.qWait(300)  # The end of the animations.
    image = demo.window.grabWindow()
    if region:
        scale = image.width() / demo.window.width()
        image = image.copy(QTransform.fromScale(scale, scale).mapRect(region).toAlignedRect())
    image.save(str(IMAGES / f"{name}.png"))


def openLayers() -> DemoWindow:
    """Open the demo of the layers, like an editor of Meshroom."""
    session = Session()
    demo = DemoWindow("UiDemo_1", "Layers.qml", backend=Backend(session), session=session,
                      errors=ErrorCatcher())
    demo.window.resize(960, 600)
    demo.session = session
    return demo


def makeWindows() -> None:
    """Make the pictures of whole windows."""
    demo = openLayers()
    savePicture(demo, "layers")
    receive(demo.session, "state", state="changed")
    savePicture(demo, "blocked")
    receive(demo.session, "state", state="same")
    demo.click("colorField")
    savePicture(demo, "colorDialog")

    demo = DemoWindow(mainFile="Square.qml")
    demo.window.resize(960, 600)
    savePicture(demo, "square")

    demo = DemoWindow(mainFile="PlainWindow.qml")
    savePicture(demo, "plainWindow")


def makeTutorial(folder: Path) -> None:
    """Make the picture of the window that the tutorial builds."""
    writeCode("firstEditor.md", folder)
    sys.path.insert(0, str(folder))
    from discLib.editor import MAIN_FILE, Backend
    session = Session()
    demo = DemoWindow("DrawDisc", MAIN_FILE, backend=Backend(session), session=session)
    savePicture(demo, "firstEditor")


def makeComponents() -> None:
    """Make one picture for each component, from the examples of the demo."""
    demo = DemoWindow(mainFile="Components.qml")
    demo.window.resize(1000, 4200)  # Everything is visible without scrolling.
    QTest.qWait(300)
    for name in COMPONENTS:
        examples = demo.find(f"{name}Example").childItems()[1]
        region = examples.mapRectToScene(examples.childrenRect()).adjusted(-12, -12, 12, 12)
        savePicture(demo, f"components/{name}", region)


if __name__ == "__main__":
    app = QGuiApplication([])
    if sys.platform == "win32":
        app.setFont(QFont("Segoe UI", 9))
    makeWindows()
    with TemporaryDirectory() as folder:
        makeTutorial(Path(folder))
    makeComponents()
