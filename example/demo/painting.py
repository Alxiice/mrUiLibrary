"""What the demo that paints keeps in its node. The window and the node draw it with this code.

A painting is an image, and the strokes that are painted on it. The node has a small file for each
stroke, so a save only adds the new strokes, not another image.
"""
import json
from collections.abc import Callable
from dataclasses import asdict, dataclass

from PySide6.QtCore import QBuffer, QIODevice, QPointF, Qt
from PySide6.QtGui import QColor, QImage, QPainter, QPen

SIZE = 512
# Then the image becomes the base of the next strokes. With more strokes, a painting takes longer
# to open. With fewer, the undo steps of Meshroom keep more images.
MAX_STROKES = 20


@dataclass(frozen=True)
class Stroke:
    """A line that follows the mouse."""

    color: str
    points: tuple[tuple[float, float], ...]


@dataclass(frozen=True, eq=False)
class Painting:
    """An image with strokes. It is never modified: painting makes another one."""

    base: QImage
    strokes: tuple[Stroke, ...]
    image: QImage  # The base with the strokes, to show it without drawing them again.


def makeBlank() -> Painting:
    image = QImage(SIZE, SIZE, QImage.Format.Format_RGB32)
    image.fill(QColor("#e8e4da"))
    return Painting(image, (), image)


def drawLine(image: QImage, color: str, start: QPointF, end: QPointF) -> None:
    """Draw a part of a stroke."""
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(QPen(QColor(color), 16, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    painter.drawLine(start, end)
    painter.drawPoint(end)  # For a click: Qt does not draw a line without length.
    painter.end()


def addStroke(painting: Painting, stroke: Stroke) -> Painting:
    """Return the painting with another stroke, which its image already shows.

    When there are too many strokes, the image becomes the base of the next ones.
    """
    strokes = (*painting.strokes, stroke)
    if len(strokes) > MAX_STROKES:
        return Painting(painting.image, (), painting.image)
    return Painting(painting.base, strokes, painting.image)


def toPng(image: QImage) -> bytes:
    buffer = QBuffer()
    buffer.open(QIODevice.OpenModeFlag.WriteOnly)
    image.save(buffer, "PNG")
    return buffer.data().data()


def toJson(painting: Painting, writeData: Callable[[str, bytes, str], str]) -> str:
    """Write the files of the painting, and return the text of the node, which has their names.

    writeData: the function of the session. A file that is already in the node changes nothing.
    """
    return json.dumps({
        "image": writeData("images", toPng(painting.base), ".png"),
        "strokes": [writeData("strokes", json.dumps(asdict(stroke)).encode(), ".json")
                    for stroke in painting.strokes],
    })


def fromJson(text: str, readData: Callable[[str], bytes]) -> Painting:
    """Return the painting of a node, from its text. It is blank if nothing was saved yet.

    readData: function that returns the content of a file, in the editor or in the node.
    """
    if not text:
        return makeBlank()
    names = json.loads(text)
    base = QImage.fromData(readData(names["image"]))
    if base.isNull():
        raise ValueError(f"Cannot read the image '{names['image']}'.")
    strokes = tuple(Stroke(**json.loads(readData(name))) for name in names["strokes"])
    image = QImage(base)
    for stroke in strokes:
        points = [QPointF(*point) for point in stroke.points]
        # Like in the window: a first point, then a line for each move of the mouse.
        for start, end in zip([points[0], *points], points):
            drawLine(image, stroke.color, start, end)
    return Painting(base, strokes, image)
