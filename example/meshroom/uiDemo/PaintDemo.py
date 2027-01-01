__version__ = "1.0"

from functools import partial
from pathlib import Path

from meshroom.core import desc

from .nodeLink.dataEmbedding import makeDataEmbedding, readData
from .nodeLink.jsonParam import JsonParam


class PaintDemo(desc.Node):
    """
Paint an image in an editor.

The strokes are inside the project, in hidden attributes of the node.
"""

    category = "Other"

    inputs = [
        desc.PushButtonParam(
            name="edit",
            label="Edit",
            description="Open the editor.",
        ),
        JsonParam(
            name="painting",
            label="Painting",
            description="Names of the files of the painting, as JSON. Do not edit it by hand.",
            value="",
            advanced=True,
        ),
        makeDataEmbedding("images"),
        makeDataEmbedding("strokes"),
    ]

    outputs = [
        desc.File(
            name="output",
            label="Image",
            description="The painted image.",
            semantic="image",
            value="{nodeCacheFolder}/painting.png",
        ),
    ]

    def onEditClicked(self, node) -> None:
        from .nodeLink.launcher import openEditor
        openEditor(node, "demo.paint", savedAttribute="painting",
                   dataNames=["images", "strokes"])

    def processChunk(self, chunk) -> None:
        """Draw the strokes again, with the code of the editor."""
        from demo.painting import fromJson, toPng  # They need the Qt of the plugin.
        painting = fromJson(chunk.node.painting.value, partial(readData, chunk.node))
        Path(chunk.node.output.value).write_bytes(toPng(painting.image))
