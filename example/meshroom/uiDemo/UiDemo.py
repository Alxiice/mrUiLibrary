__version__ = "1.0"

from meshroom.core import desc

from .nodeLink.jsonParam import JsonParam


class UiDemo(desc.InitNode):
    """
Open the demos of mrUiLibrary.

Clicking a button again brings its window forward. Only the Layers demo saves its work in the node.
"""

    category = "Other"

    inputs = [
        desc.PushButtonParam(
            name="openComponents",
            label="Components",
            description="See every component of the library, in its different states.",
        ),
        desc.PushButtonParam(
            name="openSquare",
            label="Square",
            description="Edit a square with tools and settings. Each change can be undone.",
        ),
        desc.PushButtonParam(
            name="openLayers",
            label="Layers",
            description="Edit a list of layers, and save it in this node.",
        ),
        desc.PushButtonParam(
            name="openPlainWindow",
            label="Plain Window",
            description="Use a few components in a window of Qt, with other colors.",
        ),
        desc.ColorParam(
            name="background",
            label="Background",
            description="Color behind the layers. Changing it reloads the Layers window.",
            value="#16181a",
        ),
        JsonParam(
            name="layers",
            label="Layers",
            description="Layers saved by the demo, as JSON. Do not edit them by hand.",
            value="",
            advanced=True,
        ),
    ]

    # Meshroom calls the method that has the name of the button. The launcher is imported there,
    # because it needs Qt and the node must also load without it.

    def onOpenComponentsClicked(self, node) -> None:
        from .nodeLink.launcher import openEditor
        openEditor(node, "demo.components")

    def onOpenSquareClicked(self, node) -> None:
        from .nodeLink.launcher import openEditor
        openEditor(node, "demo.square")

    def onOpenLayersClicked(self, node) -> None:
        from .nodeLink.launcher import openEditor
        openEditor(node, "demo.layers", inputNames=["background"],
                   savedAttribute="layers")

    def onOpenPlainWindowClicked(self, node) -> None:
        from .nodeLink.launcher import openEditor
        openEditor(node, "demo.plainWindow")
